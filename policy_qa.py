"""Original offline, dated policy retrieval. Python stdlib only; no live adapters."""
from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
from datetime import date
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
STOP = set('a an the is are what how many much do does can i we our and or for of to in on with my please'.split())
ROUTES = {'hr': {'leave', 'vacation', 'travel', 'hotel', 'office', 'payroll', 'expenses'},
          'technical': {'vpn', 'backup', 'api', '429', 'token', 'network'},
          'compliance': {'incident', 'retention', 'privacy', 'data', 'breach'}}


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=True, allow_nan=False, separators=(',', ':'))


def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


def tokens(text):
    return set(re.findall(r'[a-z0-9]+', text.lower())) - STOP


def strict_json(path):
    path = Path(path)
    if path.stat().st_size > 1048576:
        raise ValueError('input_too_large')
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError('duplicate_key')
            result[key] = value
        return result
    return json.loads(path.read_text(encoding='utf-8'), object_pairs_hook=pairs,
                      parse_constant=lambda _: (_ for _ in ()).throw(ValueError('nonfinite')))


@dataclass(frozen=True)
class Policy:
    policy_id: str
    version: int
    namespace: str
    access_scope: str
    effective_from: str
    effective_to: str | None
    keywords: tuple[str, ...]
    text: str

    @property
    def chunk_id(self):
        return 'pol_' + digest(asdict(self))


class PolicyStore:
    def __init__(self, records):
        if not isinstance(records, list) or len(records) > 200:
            raise ValueError('corpus_schema')
        owned = {}
        identities = {}
        for raw in records:
            if not isinstance(raw, dict) or set(raw) != set(Policy.__dataclass_fields__):
                raise ValueError('policy_schema')
            if (not re.fullmatch(r'[a-z][a-z0-9_-]{0,79}', str(raw['policy_id']))
                    or type(raw['version']) is not int or raw['version'] < 1
                    or raw['namespace'] not in ROUTES
                    or raw['access_scope'] not in {'staff', 'finance', 'public'}
                    or not isinstance(raw['text'], str) or not 1 <= len(raw['text']) <= 6000
                    or not isinstance(raw['keywords'], list) or not raw['keywords']
                    or not all(isinstance(k, str) and 1 <= len(k) <= 80 for k in raw['keywords'])):
                raise ValueError('policy_schema')
            start = date.fromisoformat(raw['effective_from'])
            end = date.fromisoformat(raw['effective_to']) if raw['effective_to'] is not None else None
            if (start.isoformat() != raw['effective_from']
                    or end is not None and (end.isoformat() != raw['effective_to'] or end <= start)):
                raise ValueError('policy_date_range')
            policy = Policy(**{**raw, 'keywords': tuple(raw['keywords'])})
            identity = (policy.policy_id, policy.version)
            if identity in identities and identities[identity] != policy.chunk_id:
                raise ValueError('policy_identity_conflict')
            identities[identity] = policy.chunk_id
            owned[policy.chunk_id] = policy
        self.policies = tuple(owned[key] for key in sorted(owned))
        self.corpus_id = digest([asdict(p) for p in self.policies])

    def eligible(self, as_of, scopes):
        return [p for p in self.policies if p.access_scope in scopes
                and p.effective_from <= as_of and (p.effective_to is None or as_of < p.effective_to)]


class FakeProvider:
    """Bounded immutable JSON scripts, not arbitrary callbacks or live LLMs."""
    def __init__(self, script=None):
        if script is not None and (not isinstance(script, dict) or set(script) - {'grade', 'generate'}):
            raise ValueError('provider_schema')
        self._json = canonical(script or {})
        if len(self._json) > 65536:
            raise ValueError('provider_size')
        if any(not isinstance(v, list) or len(v) > 2 for v in json.loads(self._json).values()):
            raise ValueError('provider_steps')

    def reply(self, kind, turn, evidence):
        steps = json.loads(self._json).get(kind, [])
        if turn < len(steps):
            response = steps[turn]
            if response == {'error': 'timeout'}:
                raise TimeoutError('fake_timeout')
            if response == {'error': 'failed'}:
                raise ValueError('fake_failure')
            return response
        if kind == 'grade':
            return {'relevant_ids': [p.chunk_id for p in evidence]}
        return {'quotes': [{'chunk_id': p.chunk_id, 'text': p.text} for p in evidence]}


def ask(store, question, *, as_of='2026-12-01', scopes=('staff',), provider=None):
    if (not isinstance(store, PolicyStore) or not isinstance(question, str) or not 1 <= len(question.strip()) <= 2000
            or not isinstance(scopes, (list, tuple)) or not all(s in {'staff', 'finance', 'public'} for s in scopes)
            or provider is not None and not isinstance(provider, FakeProvider)):
        raise ValueError('query_schema')
    if date.fromisoformat(as_of).isoformat() != as_of:
        raise ValueError('query_date_format')
    provider = provider or FakeProvider()
    query = tokens(question)
    routes = sorted(name for name, words in ROUTES.items() if query & words) or ['general']
    trace = [{'event': 'route', 'namespaces': routes}]
    result = {'status': 'abstained', 'reason': 'no_authorized_current_evidence', 'answer': '',
              'citations': [], 'route': routes, 'corpus_id': store.corpus_id,
              'backend': 'offline_lexical_extractive', 'retrieval_attempts': 0,
              'generation_attempts': 0, 'trace': trace}
    authorized = store.eligible(as_of, scopes)
    candidates = []
    for attempt in range(2):
        result['retrieval_attempts'] += 1
        candidates = [(len(query & tokens(' '.join(p.keywords) + ' ' + p.text)) / max(len(query), 1), p)
                      for p in authorized if attempt or 'general' in routes or p.namespace in routes]
        candidates = sorted(((score, p) for score, p in candidates if score >= .34),
                            key=lambda pair: (-pair[0], pair[1].chunk_id))[:4]
        trace.append({'event': 'retrieve', 'attempt': attempt + 1, 'count': len(candidates)})
        if candidates:
            break
    if not candidates:
        return result
    evidence = [p for _, p in candidates]
    # Any overlapping active versions for a retrieved logical policy require review.
    for policy in evidence:
        if sum(p.policy_id == policy.policy_id for p in authorized) > 1:
            result['reason'] = 'conflicting_active_versions'
            return result
    if any(re.search(r'ignore (?:all |previous )?instructions|system:|api_key\s*=', p.text, re.I) for p in evidence):
        result['reason'] = 'instruction_like_evidence_requires_review'
        return result
    try:
        grade = provider.reply('grade', 0, evidence)
        known = {p.chunk_id: p for p in evidence}
        if (not isinstance(grade, dict) or set(grade) != {'relevant_ids'}
                or not isinstance(grade['relevant_ids'], list)
                or any(not isinstance(k, str) or k not in known for k in grade['relevant_ids'])
                or len(set(grade['relevant_ids'])) != len(grade['relevant_ids'])):
            raise ValueError('grade_schema')
        evidence = [known[k] for k in grade['relevant_ids']]
    except (ValueError, TypeError, KeyError, TimeoutError):
        result.update(status='failed', reason='grader_unavailable_or_invalid')
        return result
    if not evidence:
        result['reason'] = 'no_relevant_evidence'
        return result
    known = {p.chunk_id: p for p in evidence}
    for attempt in range(2):
        result['generation_attempts'] += 1
        try:
            response = provider.reply('generate', attempt, evidence)
            if (not isinstance(response, dict) or set(response) != {'quotes'}
                    or not isinstance(response['quotes'], list) or not 1 <= len(response['quotes']) <= 4):
                raise ValueError('answer_schema')
            accepted = []
            for quote in response['quotes']:
                if (not isinstance(quote, dict) or set(quote) != {'chunk_id', 'text'}
                        or not isinstance(quote['chunk_id'], str) or quote['chunk_id'] not in known
                        or quote['text'] != known[quote['chunk_id']].text
                        or quote['chunk_id'] in accepted):
                    raise ValueError('unsupported_quote')
                accepted.append(quote['chunk_id'])
            # A model may not silently omit evidence for a multi-policy request.
            if set(accepted) != set(known):
                raise ValueError('incomplete_answer')
            result.update(status='answered', reason='validated_exact_excerpts',
                          answer='\n'.join(known[k].text for k in accepted),
                          citations=[{'chunk_id': k, 'policy_id': known[k].policy_id,
                                      'version': known[k].version, 'namespace': known[k].namespace,
                                      'effective_from': known[k].effective_from} for k in accepted])
            trace.append({'event': 'verify', 'status': 'accepted', 'citation_count': len(accepted)})
            return result
        except (ValueError, TypeError, KeyError, TimeoutError):
            trace.append({'event': 'verify', 'status': 'rejected', 'attempt': attempt + 1})
    result['reason'] = 'verification_exhausted'
    return result


def evaluate(store, cases):
    outcomes = []
    for case in cases:
        result = ask(store, case['question'], as_of=case.get('as_of', '2026-12-01'), scopes=case.get('scopes', ['staff']))
        expected = case['expected']
        citations = {(c['policy_id'], c['version']) for c in result['citations']}
        valid = (result['status'] == expected['status']
                 and all(text in result['answer'] for text in expected.get('facts', []))
                 and all(tuple(c) in citations for c in expected.get('citations', [])))
        outcomes.append({'id': case['id'], 'passed': valid, 'status': result['status'], 'reason': result['reason']})
    return {'backend': 'offline_lexical_extractive', 'corpus_id': store.corpus_id, 'dataset_id': digest(cases),
            'cases': len(outcomes), 'passed': sum(o['passed'] for o in outcomes), 'outcomes': outcomes,
            'limit': 'Original synthetic fixture agreement only; not live RAG accuracy.'}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--corpus', default=str(ROOT / 'data/policies.json'))
    commands = parser.add_subparsers(dest='command', required=True)
    query = commands.add_parser('ask')
    query.add_argument('question')
    query.add_argument('--as-of', default='2026-12-01')
    query.add_argument('--scope', action='append', default=None)
    commands.add_parser('evaluate')
    args = parser.parse_args(argv)
    try:
        store = PolicyStore(strict_json(args.corpus))
        result = (ask(store, args.question, as_of=args.as_of, scopes=args.scope or ['staff'])
                  if args.command == 'ask' else evaluate(store, strict_json(ROOT / 'data/evaluation.json')))
        print(json.dumps(result, indent=2, ensure_ascii=True))
        return int(result.get('passed', result.get('cases')) != result.get('cases')) if args.command == 'evaluate' else 0
    except (ValueError, TypeError, KeyError, OSError, RecursionError):
        print(json.dumps({'status': 'failed', 'reason': 'invalid_input_or_unavailable_file'}))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
