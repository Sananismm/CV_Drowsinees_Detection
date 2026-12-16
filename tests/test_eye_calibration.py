import pytest
from app.eye_calibration import CalibratedClassifier, estimate


def make():
    return estimate([.29,.30,.31]*15,[.08,.09,.10]*10,[.29,.30,.31]*7,[.08,.09,.10]*7)


def test_calibration_separates_independent_holdout_and_hysteresis():
    result=make(); assert .1 < result.close_threshold < result.reopen_threshold < .29
    classifier=CalibratedClassifier(result)
    middle=(result.close_threshold+result.reopen_threshold)/2
    assert classifier.update(middle)=='UNKNOWN'
    assert classifier.update(.31)=='OPEN'
    assert classifier.update(middle)=='OPEN'
    assert classifier.update(.08)=='CLOSED'
    assert classifier.update(middle)=='CLOSED'
    assert classifier.update(None)=='UNKNOWN'
    assert classifier.update(middle)=='UNKNOWN'
    assert classifier.update(.31)=='OPEN'


def test_calibration_rejects_overlap_bad_coverage_and_bad_holdout():
    with pytest.raises(ValueError,match='overlap'):
        estimate([.2]*30,[.19]*20,[.2]*15,[.19]*15)
    with pytest.raises(ValueError,match='coverage'):
        estimate([.3]*30,[.1]*20,[.3]*15,[.1]*15,open_total=100)
    with pytest.raises(ValueError,match='held-out'):
        estimate([.3]*30,[.1]*20,[.3]*15,[.3]*15)
    with pytest.raises(ValueError,match='too few'):
        estimate([.3]*29,[.1]*20,[.3]*15,[.1]*15)


def test_calibration_persistence_rejects_tampering(tmp_path):
    import json
    from app.eye_calibration import load_calibration, save_calibration
    path=tmp_path/'calibration.json'; value=make(); save_calibration(value,path)
    assert load_calibration(path)==value
    assert path.stat().st_mode & 0o077 == 0
    data=json.loads(path.read_text());data['close_threshold']=.9
    path.write_text(json.dumps(data))
    with pytest.raises(ValueError): load_calibration(path)


def test_calibrated_mode_feeds_real_sg2_and_resets_on_face_loss():
    import copy
    import json
    import numpy as np
    from app.pipeline import ROOT
    from module_2.processor import SG2Processor
    from test_closure_flow import geometry
    baseline=json.loads((ROOT/'module_2/final_method.json').read_text())['selected']
    calibration=make()
    processor=SG2Processor(method_config=baseline,threshold=calibration.close_threshold,
                           classification_filter=CalibratedClassifier(calibration))
    fixture=json.loads((ROOT/'module_2/tests/fixtures/sg1_v1_ok.json').read_text())
    frame=np.zeros((fixture['image_height'],fixture['image_width'],3),dtype=np.uint8)
    states=[]
    for i,closed in enumerate((False,True,True,False,False)):
        packet=geometry(copy.deepcopy(fixture),closed)
        packet.update(frame_id=i,timestamp_ms=i*50)
        out,_,_=processor.process(packet,frame,frame_id=i,timestamp_sec=i*.05)
        states.append(out['eye_state'])
    assert states==['OPEN','CLOSED','CLOSED','CLOSED','OPEN']
    missing=copy.deepcopy(fixture);missing.update(frame_id=5,timestamp_ms=250,status='NO_FACE',landmark_count=0,landmarks_xy_normalized=[],face_bbox_xyxy=None)
    out,_,_=processor.process(missing,frame,frame_id=5,timestamp_sec=.25)
    assert out['eye_state']=='UNKNOWN'
    processor.flush()


def test_bound_calibration_rejects_different_camera_or_frame_size(tmp_path):
    from app.eye_calibration import save_bound_calibration,load_bound_calibration
    path=tmp_path/'calibration.json'; context={'camera':0,'width':640,'height':480,'long_side':256}
    save_bound_calibration(make(),context,path)
    assert load_bound_calibration(path,context)==make()
    with pytest.raises(ValueError,match='does not match'):
        load_bound_calibration(path,dict(context,width=1280))


def test_invalid_or_post_gap_deadband_does_not_reuse_closed_state():
    import copy
    import json
    import numpy as np
    from app.pipeline import ROOT
    from module_2.processor import SG2Processor
    from test_closure_flow import geometry
    config=json.loads((ROOT/'module_2/final_method.json').read_text())['selected']; calibration=make()
    processor=SG2Processor(method_config=config,threshold=calibration.close_threshold,
                           classification_filter=CalibratedClassifier(calibration))
    fixture=json.loads((ROOT/'module_2/tests/fixtures/sg1_v1_ok.json').read_text())
    frame=np.zeros((fixture['image_height'],fixture['image_width'],3),dtype=np.uint8)
    closed=geometry(copy.deepcopy(fixture),True);closed.update(frame_id=0,timestamp_ms=0)
    assert processor.process(closed,frame,frame_id=0,timestamp_sec=0)[0]['eye_state']=='CLOSED'
    middle=(calibration.close_threshold+calibration.reopen_threshold)/2
    packet=copy.deepcopy(fixture);packet.update(frame_id=1,timestamp_ms=500)
    for indices,x in (([33,160,158,133,153,144],.10),([362,385,387,263,373,380],.50)):
        gap=middle * (.2 * fixture['image_width']) / (2 * fixture['image_height'])
        coords=[(x,.4),(x+.05,.4-gap),(x+.15,.4-gap),(x+.20,.4),(x+.15,.4+gap),(x+.05,.4+gap)]
        for index,xy in zip(indices,coords): packet['landmarks_xy_normalized'][index]=list(xy)
    assert processor.process(packet,frame,frame_id=1,timestamp_sec=.5)[0]['eye_state']=='UNKNOWN'
    processor.flush()


def test_bound_calibration_rejects_boolean_context_values(tmp_path):
    import json
    from app.eye_calibration import save_bound_calibration,load_bound_calibration
    path=tmp_path/'calibration.json';context={'camera':0,'width':640,'height':480,'long_side':256}
    save_bound_calibration(make(),context,path)
    value=json.loads(path.read_text());value['context']['camera']=False;path.write_text(json.dumps(value))
    with pytest.raises(ValueError,match='context'):
        load_bound_calibration(path,context)
