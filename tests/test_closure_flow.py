"""Synthetic geometry regression through the actual app SG2–SG6 flow."""
import copy
import json
from pathlib import Path
import numpy as np
from app.pipeline import Pipeline, ROOT
from embedded_6.sg5_handoff.consume import hardware_request


def geometry(record, closed):
    points = record['landmarks_xy_normalized']
    # Two valid six-point polygons with the same widths and distinct lid gaps.
    gap = .003 if closed else .04
    for indices, x in (([33,160,158,133,153,144],.10),([362,385,387,263,373,380],.50)):
        coords=[(x,.40),(x+.05,.40-gap),(x+.15,.40-gap),(x+.20,.40),(x+.15,.40+gap),(x+.05,.40+gap)]
        for index, xy in zip(indices,coords): points[index]=list(xy)
    return record


def test_closure_override_reopens_and_face_loss_censors(monkeypatch):
    import sg1_detector
    fixture=json.loads((ROOT/'module_2/tests/fixtures/sg1_v1_ok.json').read_text())
    class Detector:
        def __init__(self,*args): self.state='open'
        def process(self,frame,frame_id,timestamp_ms):
            record=copy.deepcopy(fixture); record.update(frame_id=frame_id,timestamp_ms=timestamp_ms,inference_ms=0.0)
            if self.state=='missing':
                record.update(status='NO_FACE',face_bbox_xyxy=None,landmarks_xy_normalized=[],landmark_count=0)
                return record
            return geometry(record,self.state=='closed')
        def close(self): pass
    monkeypatch.setattr(sg1_detector,'SG1FaceLandmarkDetector',Detector)
    pipeline=Pipeline(ROOT/'module_1/models/face_landmarker.task',session='synthetic-test')
    frame=np.zeros((fixture['image_height'],fixture['image_width'],3),dtype=np.uint8)
    outputs=[]
    try:
        for i in range(240):
            pipeline.detector.state = 'open' if i<40 or i>=100 else 'closed'
            result=pipeline.process(frame,i,i*50)
            if result['decision_updated']: outputs.append((i,result['eye'],result['temporal'],result['decision']))
        closed=[r for r in outputs if r[3]['status']=='OK' and r[3]['driver_state']=='DROWSY' and r[3]['reason']=='prolonged eye-closure override']
        assert closed and hardware_request(closed[0][3])['buzzer_requested'] is True
        assert outputs[-1][1]['eye_state']=='OPEN'
        assert outputs[-1][3]['driver_state'] in ('NORMAL','WARNING')
        for i in range(240,280):
            pipeline.detector.state='missing'
            result=pipeline.process(frame,i,i*50)
            if result['decision_updated']:
                assert result['decision']['status']=='INSUFFICIENT_EVIDENCE'
                assert result['temporal']['eye_closure_s']==0
                assert hardware_request(result['decision'])['buzzer_requested'] is False
    finally: pipeline.close()


def test_repeated_brief_blinks_do_not_trigger_override(monkeypatch):
    import sg1_detector
    fixture=json.loads((ROOT/'module_2/tests/fixtures/sg1_v1_ok.json').read_text())
    class Detector:
        def __init__(self,*args): pass
        def process(self,frame,frame_id,timestamp_ms):
            record=copy.deepcopy(fixture); record.update(frame_id=frame_id,timestamp_ms=timestamp_ms,inference_ms=0.0)
            return geometry(record, frame_id % 40 in (10, 11))
        def close(self): pass
    monkeypatch.setattr(sg1_detector,'SG1FaceLandmarkDetector',Detector)
    pipeline=Pipeline(ROOT/'module_1/models/face_landmarker.task',session='synthetic-blinks')
    frame=np.zeros((fixture['image_height'],fixture['image_width'],3),dtype=np.uint8)
    try:
        outputs=[]
        for i in range(240):
            result=pipeline.process(frame,i,i*50)
            if result['decision_updated']: outputs.append(result['decision'])
        assert all(row['driver_state'] != 'DROWSY' for row in outputs if row['status']=='OK')
        assert not any(hardware_request(row)['buzzer_requested'] for row in outputs)
    finally: pipeline.close()
