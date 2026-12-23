import os
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from PySide6.QtWidgets import QApplication
from app.calibration_wizard import CalibrationWizard


def test_wizard_rejects_empty_or_overlapping_samples():
    app=QApplication.instance() or QApplication([])
    class Runtime: session_id='session'
    wizard=CalibrationWizard(Runtime(),{'camera':0,'width':640,'height':480,'long_side':256})
    wizard.finish()
    assert wizard.candidate is None
    assert 'rejected' in wizard.prompt.text().lower()
    assert not wizard.apply_button.isEnabled()
    wizard.samples={'train_open':[.2]*40,'train_closed':[.19]*30,
                    'validation_open':[.2]*20,'validation_closed':[.19]*20}
    wizard.totals={key:len(value) for key,value in wizard.samples.items()}
    wizard.finish()
    assert wizard.candidate is None and not wizard.apply_button.isEnabled()
    wizard.close()


def test_wizard_accepts_only_separate_successful_holdout():
    app=QApplication.instance() or QApplication([])
    class Runtime: session_id='session'
    wizard=CalibrationWizard(Runtime(),{'camera':0,'width':640,'height':480,'long_side':256})
    wizard.samples={'train_open':[.30]*40,'train_closed':[.08]*30,
                    'validation_open':[.29]*20,'validation_closed':[.09]*20}
    wizard.totals={key:len(value) for key,value in wizard.samples.items()}
    wizard.finish()
    assert wizard.candidate is not None and wizard.apply_button.isEnabled()
    assert wizard.candidate.close_threshold < wizard.candidate.reopen_threshold
    wizard.close()
