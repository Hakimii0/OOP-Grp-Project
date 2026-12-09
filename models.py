"""Semenggoh Wildlife Guardian - standalone OOP teaching models.
All commercial transactions, animal records and ranger profiles are demonstrations.
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date

class GuardianError(Exception): pass
class ValidationError(GuardianError): pass
class PermissionDenied(GuardianError): pass
class BookingError(GuardianError): pass

@dataclass
class TicketType:
    code: str
    label: str
    price_sen: int
    def total(self, quantity: int) -> int:
        if not 1 <= quantity <= 10: raise ValidationError('Select 1 to 10 visitors.')
        return self.price_sen * quantity

class SessionPolicy:
    TIMES = {'morning':'08:00-10:00 (feeding normally 09:00-10:00)',
             'afternoon':'14:00-16:00 (feeding normally 15:00-16:00)'}
    @staticmethod
    def check_day(value: str):
        try: day = date.fromisoformat(value)
        except ValueError: raise ValidationError('Choose a valid visit date.')
        if day < date.today(): raise ValidationError('Visit date cannot be in the past.')
        return day
    @classmethod
    def validate_session(cls, session: str):
        if session not in cls.TIMES: raise ValidationError('Choose morning or afternoon session.')
        return cls.TIMES[session]

class PaymentMethod(ABC):
    @abstractmethod
    def confirm(self, amount_sen: int) -> bool: ...
    @abstractmethod
    def label(self) -> str: ...

class DemoOnlinePayment(PaymentMethod):
    def confirm(self, amount_sen): return amount_sen >= 0
    def label(self): return 'Online demonstration - no actual money collected'

class CounterPayment(PaymentMethod):
    def confirm(self, amount_sen): return False # staff must confirm separately
    def label(self): return 'Pay at counter - pending staff confirmation'

@dataclass
class OrangutanFact:
    title: str
    description: str
    category: str
    def short_label(self): return f'{self.category}: {self.title}'
