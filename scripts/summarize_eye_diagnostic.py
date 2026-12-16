#!/usr/bin/env python3
"""Summarize private operator-marked EAR observations; never copy them into git."""
import argparse
import csv
import json
import math
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def quantile(values, q):
    values=sorted(values); pos=(len(values)-1)*q; lo=int(pos); hi=min(lo+1,len(values)-1)
    return values[lo]+(values[hi]-values[lo])*(pos-lo)


def summarize(rows, margin_s=.5):
    """Discard boundary margins; labels are timed prompts, not verified actions."""
    if not rows: raise ValueError('diagnostic contains no observations')
    groups=[]
    for row in rows:
        elapsed=float(row['elapsed_s']); phase_s=float(row['phase_s']); name=row['phase']
        if not math.isfinite(elapsed) or not math.isfinite(phase_s): raise ValueError('invalid timestamp')
        if not groups or name != groups[-1]['name'] or phase_s < groups[-1]['last_phase_s']:
            groups.append({'name':name,'rows':[],'last_phase_s':phase_s})
        groups[-1]['rows'].append(row); groups[-1]['last_phase_s']=phase_s
    result={'marker_note':'Operator prompt intervals; half-second boundaries excluded; actions are not independently labelled.',
            'total_rows':len(rows),'phases':[]}
    for group in groups:
        name=group['name']; observed=group['rows']; last=float(observed[-1]['phase_s'])
        inside=[r for r in observed if margin_s<=float(r['phase_s'])<=last-margin_s]
        valid=[r for r in inside if r['eye_valid']=='True' and r.get('ear') not in ('',None)]
        values=[float(r['ear']) for r in valid]
        if any(not math.isfinite(v) for v in values): raise ValueError('invalid EAR')
        expected='OPEN' if name=='open' else ('CLOSED' if name.startswith('closed_') else None)
        counts={state:sum(r['filtered_eye_state']==state for r in inside) for state in ('OPEN','CLOSED','UNKNOWN')}
        stats=None if not values else {'min':min(values),'p10':quantile(values,.1),'median':statistics.median(values),'p90':quantile(values,.9),'max':max(values)}
        incorrect=None if expected is None else counts['CLOSED' if expected=='OPEN' else 'OPEN']
        durations=[float(r['closure_s']) for r in inside if r.get('closure_s') not in ('',None)]
        reasons={}
        for r in inside:
            if r.get('decision_status') and r['decision_status']!='OK':
                reason=r.get('decision_reason') or r['decision_status']; reasons[reason]=reasons.get(reason,0)+1
        result['phases'].append({'phase':name,'samples':len(inside),'valid_samples':len(valid),'ear':stats,
            'state_counts':counts,'incorrect_known_state_count':incorrect,
            'max_observed_closure_s':max(durations) if durations else None,'non_ok_reasons':reasons})
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv'); parser.add_argument('--output',required=True)
    args=parser.parse_args(); output=Path(args.output).expanduser().resolve()
    if output.is_relative_to(ROOT): parser.error('Summary contains private measurements; save outside repository')
    with open(args.csv,newline='',encoding='utf-8') as stream: summary=summarize(list(csv.DictReader(stream)))
    fd=__import__('os').open(output,__import__('os').O_WRONLY|__import__('os').O_CREAT|__import__('os').O_EXCL,0o600)
    with __import__('os').fdopen(fd,'w',encoding='utf-8') as stream: json.dump(summary,stream,indent=2,allow_nan=False)
    print(json.dumps(summary,indent=2,allow_nan=False))

if __name__=='__main__': main()
