"""Experimental per-driver EAR calibration. No medical or safety claim.

Thresholds are derived from labelled open/closed observations and accepted only
when separate holdout observations pass. Merely creating a calibration does not
activate it in the production pipeline.
"""
import math
from dataclasses import asdict, dataclass
from statistics import median


@dataclass(frozen=True)
class EyeCalibration:
    schema: str
    close_threshold: float
    reopen_threshold: float
    open_median: float
    closed_median: float
    train_open_n: int
    train_closed_n: int
    validation_open_n: int
    validation_closed_n: int
    validation_false_closed_rate: float
    validation_false_open_rate: float

    def to_dict(self): return asdict(self)


def _clean(values, label, minimum):
    values = list(values)
    if len(values) < minimum:
        raise ValueError(f'too few {label} observations (need {minimum})')
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or not 0.0 <= v <= 1.0 for v in values):
        raise ValueError(f'{label} observations must be finite EAR values between 0 and 1')
    return sorted(float(v) for v in values)


def _percentile(values, fraction):
    pos=(len(values)-1)*fraction; low=int(pos); high=min(low+1,len(values)-1)
    return values[low] + (values[high]-values[low]) * (pos-low)


def estimate(train_open, train_closed, validation_open, validation_closed, *,
             open_total=None, closed_total=None, validation_open_total=None, validation_closed_total=None, min_coverage=.8):
    """Estimate hysteresis thresholds and reject unseparated or poor holdout data.

    Inputs must represent distinct, operator-labelled observations; the caller
    is responsible for collecting them from separate time intervals. Optional
    totals include invalid observations and enforce minimum sensor coverage.
    Quantiles and acceptance limits are conservative engineering guardrails,
    not a validated population-wide calibration method.
    """
    if not isinstance(min_coverage,(int,float)) or isinstance(min_coverage,bool) or not math.isfinite(min_coverage) or not 0 < min_coverage <= 1:
        raise ValueError('invalid minimum coverage')
    op=_clean(train_open,'training open',30); cl=_clean(train_closed,'training closed',20)
    vo=_clean(validation_open,'validation open',15); vc=_clean(validation_closed,'validation closed',15)
    for valid,total,name in ((len(op),open_total,'open'),(len(cl),closed_total,'closed'),
                             (len(vo),validation_open_total,'validation open'),(len(vc),validation_closed_total,'validation closed')):
        if total is not None and (type(total) is not int or total < valid or total <= 0 or valid/total < min_coverage):
            raise ValueError(f'insufficient {name} observation coverage')
    closed_hi=_percentile(cl,.9); open_lo=_percentile(op,.1); gap=open_lo-closed_hi
    if gap < .025 or closed_hi >= open_lo * .85:
        raise ValueError('open and closed distributions overlap excessively')
    close=closed_hi + .4*gap; reopen=closed_hi + .6*gap
    if not .04 <= close < reopen <= .5:
        raise ValueError('calibrated thresholds are implausible')
    # Conservative static limits: holdout open should clear the reopening
    # threshold; holdout closed should fall below the closing threshold.
    false_closed=sum(v < reopen for v in vo)/len(vo)
    false_open=sum(v >= close for v in vc)/len(vc)
    if false_closed > .1 or false_open > .1:
        raise ValueError('held-out observations do not separate reliably')
    return EyeCalibration('driveguard.ear_calibration.v1',close,reopen,median(op),median(cl),len(op),len(cl),len(vo),len(vc),false_closed,false_open)


class CalibratedClassifier:
    """Hysteresis on observed EAR; invalid input resets to UNKNOWN."""
    def __init__(self, calibration):
        if not isinstance(calibration, EyeCalibration): raise TypeError('expected EyeCalibration')
        self.calibration=calibration_from_dict(calibration.to_dict()); self.state='UNKNOWN'

    def reset(self):
        self.state='UNKNOWN'

    def update(self, ear):
        if isinstance(ear, bool) or not isinstance(ear,(int,float)) or not math.isfinite(ear) or ear < 0:
            self.state='UNKNOWN'
        elif ear < self.calibration.close_threshold:
            self.state='CLOSED'
        elif ear >= self.calibration.reopen_threshold:
            self.state='OPEN'
        elif self.state not in ('OPEN','CLOSED'):
            self.state='UNKNOWN'
        return self.state


def calibration_from_dict(data):
    """Validate an untrusted serialized calibration without loading code."""
    if not isinstance(data,dict) or set(data) != set(EyeCalibration.__dataclass_fields__):
        raise ValueError('invalid calibration fields')
    result=EyeCalibration(**data)
    if result.schema != 'driveguard.ear_calibration.v1': raise ValueError('unsupported calibration version')
    numbers=(result.close_threshold,result.reopen_threshold,result.open_median,result.closed_median,
             result.validation_false_closed_rate,result.validation_false_open_rate)
    if not all(isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v) for v in numbers):
        raise ValueError('invalid calibration numeric values')
    if not (.04 <= result.close_threshold < result.reopen_threshold <= .5 and
            0 <= result.closed_median < result.close_threshold < result.reopen_threshold < result.open_median <= 1 and
            0 <= result.validation_false_closed_rate <= .1 and 0 <= result.validation_false_open_rate <= .1):
        raise ValueError('invalid calibration thresholds or validation metrics')
    counts=(result.train_open_n,result.train_closed_n,result.validation_open_n,result.validation_closed_n)
    if not all(type(v) is int and v >= minimum for v,minimum in zip(counts,(30,20,15,15))):
        raise ValueError('invalid calibration sample counts')
    return result


def load_calibration(path):
    import json
    from pathlib import Path
    return calibration_from_dict(json.loads(Path(path).read_text(encoding='utf-8')))


def save_calibration(calibration,path):
    """Atomically save aggregate calibration only, with owner-only permissions."""
    import json
    import os
    import tempfile
    from pathlib import Path
    if not isinstance(calibration,EyeCalibration): raise TypeError('expected EyeCalibration')
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
    fd,tmp=tempfile.mkstemp(prefix='.calibration-',dir=path.parent)
    try:
        with os.fdopen(fd,'w',encoding='utf-8') as stream:
            json.dump(calibration.to_dict(),stream,indent=2,allow_nan=False);stream.write('\n')
        # Validate the serialized file before replacing a previous calibration.
        load_calibration(tmp)
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)


def save_bound_calibration(calibration, context, path):
    """Save calibration tied to camera index and observed frame dimensions."""
    import json
    import os
    import tempfile
    from pathlib import Path
    calibration_from_dict(calibration.to_dict())
    if (not isinstance(context,dict) or set(context)!={'camera','width','height','long_side'} or
            any(type(v) is not int or v < 0 for v in context.values()) or
            context['width'] < 1 or context['height'] < 1 or context['long_side'] != 256):
        raise ValueError('invalid calibration camera context')
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
    fd,tmp=tempfile.mkstemp(prefix='.calibration-',dir=path.parent)
    try:
        with os.fdopen(fd,'w',encoding='utf-8') as stream:
            json.dump({'schema':'driveguard.bound_ear.v1','context':context,'calibration':calibration.to_dict()},stream,indent=2,allow_nan=False);stream.write('\n')
        load_bound_calibration(tmp,context)
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)


def load_bound_calibration(path, expected_context):
    import json
    from pathlib import Path
    data=json.loads(Path(path).read_text(encoding='utf-8'))
    if not isinstance(data,dict) or set(data)!={'schema','context','calibration'} or data['schema']!='driveguard.bound_ear.v1':
        raise ValueError('invalid bound calibration format')
    context=data['context']
    if (not isinstance(context,dict) or set(context)!={'camera','width','height','long_side'} or
            any(type(v) is not int or v < 0 for v in context.values()) or
            context['width'] < 1 or context['height'] < 1 or context['long_side'] != 256):
        raise ValueError('invalid calibration camera context')
    if context != expected_context:
        raise ValueError('saved calibration does not match the current camera and frame size')
    return calibration_from_dict(data['calibration'])
