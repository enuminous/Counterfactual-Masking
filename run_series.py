#!/usr/bin/env python3
"""COUNTERFACTUAL-MASKING-001: reproducible recursive/iterative experiment series."""
import csv, json, math, random, hashlib, itertools
from collections import defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'results'; OUT.mkdir(exist_ok=True)
SEED=20261228

def bounds(n,a,f): return max(0,a+f-n), min(a,f)
def write_csv(name, rows):
    p=OUT/name
    with p.open('w',newline='',encoding='utf-8') as fh:
        w=csv.DictWriter(fh,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    return p.name

def exp1_exact_overlap(max_n=10):
    pairs=cases=unique=0
    for n in range(max_n+1):
        cells=defaultdict(set)
        for w in range(1<<n):
            for f in range(1<<n):
                cells[(w.bit_count(),f.bit_count())].add((w&f).bit_count()); pairs+=1
        for a in range(n+1):
            for f in range(n+1):
                lo,hi=bounds(n,a,f); got=cells[(a,f)]
                assert got==set(range(lo,hi+1)),(n,a,f,got,lo,hi)
                u=(len(got)==1); theorem=(a in (0,n) or f in (0,n))
                assert u==theorem,(n,a,f,got)
                cases+=1; unique+=u
    return {'max_n':max_n,'labelled_warning_failure_pairs':pairs,'marginal_cases':cases,'uniquely_identified_cases':unique,'status':'PASS'}

def exp2_two_pumps():
    histories={'Peach_fails':(1,0),'Plum_fails':(0,1)}
    actions={'repair_none':(0,0),'repair_Peach':(1,0),'repair_Plum':(0,1),'repair_both':(1,1)}
    rows=[]
    for an,r in actions.items():
        vals={h:sum((not fail[i]) or bool(r[i]) for i in range(2)) for h,fail in histories.items()}
        rows.append({'action':an,'running_if_Peach_fails':vals['Peach_fails'],'running_if_Plum_fails':vals['Plum_fails'],'identifies_history_from_total':len(set(vals.values()))==2})
    assert [x['identifies_history_from_total'] for x in rows]==[False,True,True,False]
    return rows

def exp3_spare_sweep(nmax=9):
    rows=[]
    for n in range(2,nmax+1):
        for f in range(1,n):
            latent=list(itertools.combinations(range(n),f)); prior=len(latent)
            for k in range(n+1):
                repair=set(range(k)); groups=defaultdict(list)
                for hist in latent:
                    failed=set(hist); running=n-len(failed-repair); groups[running].append(hist)
                sizes=[len(v) for v in groups.values()]
                rows.append({'n':n,'untreated_failures':f,'spares_used':k,'candidate_histories_before':prior,'possible_totals':len(groups),'largest_posterior':max(sizes),'smallest_posterior':min(sizes),'worst_case_information_bits':round(math.log2(prior/max(sizes)),6),'best_case_information_bits':round(math.log2(prior/min(sizes)),6)})
    q={(r['n'],r['untreated_failures'],r['spares_used']):r for r in rows}
    assert q[(2,1,1)]['worst_case_information_bits']==1.0
    assert q[(2,1,2)]['worst_case_information_bits']==0.0
    return rows

def exp4_iterative_noisy(seed=SEED,trials=20000):
    rng=random.Random(seed); rows=[]
    # Couplings are intentionally explicit: positive, independent, negative, rare-event.
    for name,pw,pf in [('positive_association',.8,.8),('independent',.5,.5),('negative_association',.2,.8),('rare_event',.1,.1)]:
        W=[]; F=[]
        for _ in range(trials):
            if name=='positive_association':
                u=rng.random(); w=u<pw; f=u<pf
            elif name=='negative_association':
                u=rng.random(); w=u<pw; f=u>(1-pf)
            else: w=rng.random()<pw; f=rng.random()<pf
            W.append(w); F.append(f)
        a=sum(W); f=sum(F); h=sum(w and z for w,z in zip(W,F)); lo,hi=bounds(trials,a,f)
        assert lo<=h<=hi
        rows.append({'scenario':name,'trials':trials,'warnings':a,'untreated_failures':f,'paired_hits':h,'aggregate_hit_lower':lo,'aggregate_hit_upper':hi,'aggregate_identifies_hits':lo==hi,'precision':round(h/a,6) if a else None,'recall':round(h/f,6) if f else None,'seed':seed})
    return rows

def exp5_randomized_intervention(seed=SEED+1,trials=50000):
    rng=random.Random(seed); rows=[]
    for pf,pt in [(.05,.25),(.2,.5),(.5,.5)]:
        latent=[rng.random()<pf for _ in range(trials)]
        treated=[rng.random()<pt for _ in range(trials)]
        observed=[(not x) or t for x,t in zip(latent,treated)]
        prevented=sum(x and t for x,t in zip(latent,treated))
        rows.append({'failure_probability':pf,'repair_assignment_probability':pt,'trials':trials,'repairs_assigned':sum(treated),'simulator_latent_untreated_failures':sum(latent),'observed_failures_after_repair':sum(not x for x in observed),'simulator_known_prevented_failures':prevented,'prevented_per_repair':round(prevented/sum(treated),6) if sum(treated) else None,'seed':seed})
    return rows

def exp6_recursive_provenance():
    return [
      {'case':'independent_verifier','same_episode':False,'reasoning_inherited':False,'independent_check':True,'classification':'independent evidence channel'},
      {'case':'self_note_rechecked','same_episode':True,'reasoning_inherited':True,'independent_check':False,'classification':'self-consistency, not independent verification'},
      {'case':'second_agent_given_conclusion_only','same_episode':False,'reasoning_inherited':True,'independent_check':False,'classification':'computationally separate, informationally dependent'},
      {'case':'fresh_agent_given_problem_only','same_episode':False,'reasoning_inherited':False,'independent_check':True,'classification':'candidate independent replication; verify disclosure history'}]

def exp7_recursive_grid():
    rows=[]
    for depth in range(1,8):
        n=2**depth
        levels=sorted(set([0,1,n//4,n//2,3*n//4,n]))
        for a in levels:
            for f in levels:
                lo,hi=bounds(n,a,f)
                rows.append({'depth':depth,'n_trials':n,'warnings':a,'failures':f,'hits_lower':lo,'hits_upper':hi,'identified':lo==hi})
    return rows

def exp8_sequential_stopping(seed=SEED+2,max_trials=50000,batch=100):
    """Iteratively estimate paired hit rate; report first batch where CI excludes 0.5.
    This is a descriptive sequential demonstration, not a calibrated sequential test."""
    rng=random.Random(seed); rows=[]; w=f=h=0; stop=None
    for t in range(1,max_trials+1):
        # moderate positive association with fixed marginal rates
        u=rng.random(); ww=u<.45; ff=u<.30
        w+=ww; f+=ff; h+=ww and ff
        if t%batch==0:
            ph=h/w if w else 0.0
            se=math.sqrt(max(ph*(1-ph),0)/w) if w else 0.0
            lo=max(0,ph-1.96*se); hi=min(1,ph+1.96*se)
            rows.append({'trials':t,'warnings':w,'failures':f,'hits':h,'precision_estimate':round(ph,6),'wald95_low':round(lo,6),'wald95_high':round(hi,6)})
            if stop is None and (hi<.5 or lo>.5): stop=t
    return rows,stop

def main():
    r1=exp1_exact_overlap(); r2=exp2_two_pumps(); r3=exp3_spare_sweep(); r4=exp4_iterative_noisy(); r5=exp5_randomized_intervention(); r6=exp6_recursive_provenance(); r7=exp7_recursive_grid(); r8,stop=exp8_sequential_stopping()
    names={
      'two_pump_action_table.csv':r2,
      'spare_information_sweep.csv':r3,
      'iterative_noisy_batch.csv':r4,
      'randomized_intervention_batch.csv':r5,
      'recursive_provenance_cases.csv':r6,
      'recursive_scaling_grid.csv':r7,
      'sequential_monitoring_trace.csv':r8}
    for name,rows in names.items():
        with (OUT/name).open('w',newline='',encoding='utf-8') as fh:
            wr=csv.DictWriter(fh,fieldnames=list(rows[0])); wr.writeheader(); wr.writerows(rows)
    summary={'benchmark':'COUNTERFACTUAL-MASKING-001','seed':SEED,'exact_overlap_exhaustive':r1,'two_pump_actions':r2,'spare_information_sweep_rows':len(r3),'iterative_noisy_batch':r4,'randomized_intervention_batch':r5,'recursive_provenance':r6,'recursive_scaling_grid_rows':len(r7),'sequential_trace_rows':len(r8),'first_descriptive_ci_exclusion_batch':stop,'interpretation':'Synthetic mathematical/simulation results only; no empirical ranking of real monitors.'}
    (OUT/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    manifest=[]
    for p in sorted(OUT.iterdir()):
        if p.is_file() and p.name!='SHA256SUMS': manifest.append(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.name)
    (OUT/'SHA256SUMS').write_text('\n'.join(manifest)+'\n')
    print(json.dumps(summary,indent=2))
    print('\nSHA256SUMS\n'+(OUT/'SHA256SUMS').read_text())
if __name__=='__main__': main()
