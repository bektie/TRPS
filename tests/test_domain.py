from datetime import datetime,timedelta,timezone
import pytest
from gatelog.domain.models import Credential,ValidityPeriod,decide
NOW=datetime(2026,1,1,tzinfo=timezone.utc)
@pytest.mark.parametrize('blocked,inside,direction,delta,expected',[(False,False,'in',0,(True,'entry_allowed')),(False,True,'in',0,(False,'already_inside')),(False,True,'out',0,(True,'exit_allowed')),(False,False,'out',0,(False,'already_outside')),(True,False,'in',0,(False,'blocked')),(True,True,'out',0,(True,'exit_allowed')),(False,False,'in',1,(False,'outside_validity')),(False,False,'in',-1,(False,'outside_validity'))])
def test_access_rules(blocked,inside,direction,delta,expected):
    c=Credential('A','Demo',ValidityPeriod(NOW,NOW+timedelta(days=1)),blocked)
    assert decide(c,inside,direction,NOW+timedelta(days=delta))==expected
@pytest.mark.parametrize('direction',['in','out'])
def test_unknown(direction): assert decide(None,False,direction,NOW)==(False,'unknown_credential')
def test_invalid_period():
    with pytest.raises(ValueError): ValidityPeriod(NOW,NOW)
