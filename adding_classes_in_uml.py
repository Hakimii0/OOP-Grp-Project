total_capacity = 20
    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT COALESCE(SUM(t.quantity), 0) AS booked
            FROM tickets t
            JOIN bookings b ON b.bookingId = t.bookingId
            WHERE b.visitDate = ?
              AND b.session = ?
              AND b.status NOT IN ('CANCELLED', 'REJECTED')
            """,
            (visit_date, session),
        ).fetchone()
    return max(0, total_capacity - int(row["booked"]))


# ============================================================================
# TICKET ITEM (SQLITE-BACKED RECORD)
# ============================================================================


class TicketItem:
    """Admission pricing and QR token record associated with a booking."""

    def __init__(self, _id: str, code: str, label: str, qrToken: str,
                 priceSen: int = 500):
        self.ticketId = _id
        self.code = code
        self.label = label
        self.qrToken = qrToken
        self.priceSen = priceSen

    def total(self, quantity: int) -> int:
        if quantity <= 0:
            raise ValidationError("Ticket quantity must be at least one.")
        return self.priceSen * quantity

    def validateTicket(self) -> bool:
        with get_connection() as connection:
            row = connection.execute(
                "SELECT used FROM tickets WHERE qrToken = ?",
                (self.qrToken,),
            ).fetchone()
        return row is not None and int(row["used"]) == 0


# BOOKING TICKET
# ============================================================================


class BookingTicket:
    """Admission booking record and checkout workflow."""

    def __init__(self, _id: str, reference: str, visitDate: str,
                 session: str, status: str, visitorId: str = ""):
        self.bookingId = _id
        self.reference = reference
        self.visitDate = visitDate
        self.session = session
        self.status = status
        self.visitorId = visitorId
        self.items: list[tuple[TicketItem, int]] = []

    def addTicketItem(self, ticket: TicketItem, quantity: int = 1) -> None:
        if not isinstance(ticket, TicketItem):
            raise ValidationError("Booking items must be TicketItem objects.")
        if quantity <= 0:
            raise ValidationError("Quantity must be at least one.")
        self.items.append((ticket, quantity))

    def calculateTotalSen(self) -> int:
        return sum(ticket.total(quantity) for ticket, quantity in self.items)

    def checkout(self, paymentMethod: PaymentMethod) -> bool:
        """Save booking/tickets and process the selected payment method."""
        if not self.items:
            raise BookingError("A booking must contain at least one ticket.")

        total_sen = self.calculateTotalSen()
        payment_label = paymentMethod.label()
        payment_confirmed = paymentMethod.confirm(total_sen)

        if isinstance(paymentMethod, OnlinePayment) and payment_confirmed:
            self.status = "PAID"
        elif isinstance(paymentMethod, CounterPayment):
            self.status = "PENDING_COUNTER"
        else:
            self.status = "PENDING_PAYMENT"

        with get_connection() as connection:
            connection.execute(
                """
                INSERT INTO bookings
                (bookingId, visitorId, reference, visitDate, session, status,
                 totalSen, paymentLabel, createdAt)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    self.bookingId, self.visitorId, self.reference,
                    self.visitDate, self.session, self.status,
                    total_sen, payment_label,
                    datetime.now().isoformat(timespec="seconds"),
                ),
            )

            for ticket, quantity in self.items:
                connection.execute(
                    """
                    INSERT INTO tickets
                    (ticketId, bookingId, code, label, qrToken, priceSen, quantity)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        ticket.ticketId, self.bookingId, ticket.code,
                        ticket.label, ticket.qrToken, ticket.priceSen, quantity,
                    ),
                )

        print(f"\nBooking reference: {self.reference}")
        print(f"Booking status   : {self.status}")
        print(f"Total            : {money_text(total_sen)}")
        return self.status == "PAID"

    def cancelBooking(self) -> bool:
        if self.status in ("CANCELLED", "REDEEMED"):
            return False
        with get_connection() as connection:
            cursor = connection.execute(
                """
                UPDATE bookings SET status = 'CANCELLED'
                WHERE bookingId = ? AND status NOT IN ('CANCELLED', 'REDEEMED')
                """,
                (self.bookingId,),
            )
        self.status = "CANCELLED"
        return cursor.rowcount == 1


# ============================================================================
# VISITOR
# ============================================================================


class Visitor:
    """Registered park guest and adopter."""

    def __init__(self, _id: str, name: str, phone: str, email: str,
                 ICorPass: str, nationality: str):
        self.visitorId = _id
        self.name = name
        self.email = email
        self.phone = phone
        self.icOrPassport = ICorPass
        self.nationality = nationality

    def register(self) -> bool:
        try:
            with get_connection() as connection:
                connection.execute(
                    """
                    INSERT INTO visitors
                    (visitorId, name, email, phone, icOrPassport, nationality)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        self.visitorId, self.name, self.email, self.phone,
                        self.icOrPassport, self.nationality,
                    ),
                )
            return True
        except sqlite3.IntegrityError:
            return False

    @staticmethod
    def logIn(email: str, ICorPass: str) -> Optional["Visitor"]:
        with get_connection() as connection:
            row = connection.execute(
                """
                SELECT * FROM visitors
                WHERE lower(email) = lower(?) AND icOrPassport = ?
                """,
                (email, ICorPass),
            ).fetchone()

        if row is None:
            return None

        return Visitor(
            row["visitorId"], row["name"], row["phone"], row["email"],
            row["icOrPassport"], row["nationality"],
        )