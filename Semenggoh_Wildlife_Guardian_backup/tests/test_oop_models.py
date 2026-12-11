"""Unit tests for the OOP requirements R1-R8 (models.py). Run: python -m unittest discover -s tests -v"""
import sys, unittest
from datetime import date, timedelta
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from models import (TicketType, SessionPolicy, PaymentMethod, DemoOnlinePayment, CounterPayment,
                    GuardianError, ValidationError, BookingError, PermissionDenied, get_payment_method)

class OOPModels(unittest.TestCase):
    def test_r1_r2_object_and_constructor(self):
        t = TicketType('demo', 'Demo', 500)
        self.assertEqual((t.code, t.label, t.price_sen), ('demo', 'Demo', 500))
        self.assertEqual(t.total(2), 1000)
        self.assertEqual(t, TicketType('demo', 'Demo', 500))

    def test_r2_constructor_rejects_bad_state(self):
        for args in (('', 'Demo', 500), ('demo', '', 500), ('demo', 'Demo', -1), ('demo', 'Demo', 5.5)):
            with self.assertRaises(ValidationError): TicketType(*args)

    def test_r3_encapsulation(self):
        t = TicketType('demo', 'Demo', 500)
        with self.assertRaises(AttributeError): t.price_sen = 0      # read-only property
        t._TicketType__price_sen  # name-mangled, not reachable as t.__price_sen
        self.assertFalse(hasattr(t, '__price_sen'))
        self.assertEqual(t.total(1), 500)

    def test_r4_abstract_cannot_instantiate(self):
        with self.assertRaises(TypeError): PaymentMethod()

    def test_r5_inheritance(self):
        for cls in (DemoOnlinePayment, CounterPayment): self.assertTrue(issubclass(cls, PaymentMethod))
        for cls in (ValidationError, BookingError, PermissionDenied): self.assertTrue(issubclass(cls, GuardianError))

    def test_r6_polymorphism(self):
        # same call, different outcome, caller never names the subclass
        self.assertTrue(get_payment_method('online_demo').confirm(500))
        self.assertFalse(get_payment_method('counter').confirm(500))
        self.assertNotEqual(get_payment_method('online_demo').label(), get_payment_method('counter').label())
        with self.assertRaises(ValidationError): get_payment_method('card')

    def test_r7_static_and_class_methods(self):
        self.assertIn('08:00', SessionPolicy.validate_session('morning'))
        self.assertEqual(SessionPolicy.check_day((date.today() + timedelta(days=1)).isoformat()), date.today() + timedelta(days=1))

    def test_r8_exceptions(self):
        with self.assertRaises(ValidationError): TicketType('a', 'A', 100).total(0)
        with self.assertRaises(ValidationError): SessionPolicy.validate_session('night')
        with self.assertRaises(ValidationError): SessionPolicy.check_day('2020-01-01')
        with self.assertRaises(ValidationError): SessionPolicy.check_day('not-a-date')

if __name__ == '__main__':
    unittest.main()
