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

class TicketType:
    """R1/R2/R3: a ticket category whose state is kept private and exposed read-only."""
    def __init__(self, code: str, label: str, price_sen: int):
        if not code or not label:
            raise ValidationError('Ticket code and label are required.')
        if not isinstance(price_sen, int) or isinstance(price_sen, bool) or price_sen < 0:
            raise ValidationError('Ticket price must be a whole number of sen, 0 or more.')
        self.__code = code
        self.__label = label
        self.__price_sen = price_sen

    @property
    def code(self) -> str: return self.__code
    @property
    def label(self) -> str: return self.__label
    @property
    def price_sen(self) -> int: return self.__price_sen

    def total(self, quantity: int) -> int:
        if not 1 <= quantity <= 10: raise ValidationError('Choose 1 to 10 visitors.')
        return self.__price_sen * quantity

    def __repr__(self): return f'TicketType(code={self.__code!r}, label={self.__label!r}, price_sen={self.__price_sen!r})'
    def __eq__(self, other):
        return isinstance(other, TicketType) and (self.code, self.label, self.price_sen) == (other.code, other.label, other.price_sen)
    def __hash__(self): return hash((self.__code, self.__label, self.__price_sen))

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


# R6: callers pick a PaymentMethod by mode and call confirm()/label() without knowing the subclass.
PAYMENT_METHODS = {'online_demo': DemoOnlinePayment(), 'counter': CounterPayment()}

def get_payment_method(mode: str) -> PaymentMethod:
    try: return PAYMENT_METHODS[mode]
    except KeyError: raise ValidationError('Choose online demo or counter payment.')
