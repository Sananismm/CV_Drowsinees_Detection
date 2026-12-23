from scripts.diagnose_eye_closure import PHASES, phase_at


def test_guided_phase_boundaries_are_ordered():
    assert phase_at(0)[1] == 'prepare'
    first_end = PHASES[0][2]
    assert phase_at(first_end - 0.01)[1] == 'prepare'
    assert phase_at(first_end)[1] == 'open'
    assert phase_at(sum(phase[2] for phase in PHASES))[1] == 'complete'
    assert {phase[1] for phase in PHASES} >= {'open', 'blink', 'closed_2a', 'closed_3a', 'closed_3b', 'face_away', 'return'}


def test_summary_excludes_prompt_boundaries_and_reports_unknown():
    from scripts.summarize_eye_diagnostic import summarize
    rows=[]
    for t,state,ear in [(0,'OPEN','.30'),(.6,'OPEN','.30'),(1.,'UNKNOWN',''),(1.5,'CLOSED','.10'),(2.,'OPEN','.30')]:
        rows.append({'elapsed_s':str(t),'phase':'open','phase_s':str(t),'eye_valid':str(bool(ear)),
                     'ear':ear,'filtered_eye_state':state,'closure_s':'','decision_status':'OK'})
    summary=summarize(rows)
    phase=summary['phases'][0]
    assert phase['samples']==3 and phase['state_counts']['UNKNOWN']==1
    assert phase['incorrect_known_state_count']==1
    assert phase['valid_samples']==2
