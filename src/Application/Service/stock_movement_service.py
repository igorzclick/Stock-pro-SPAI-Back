import csv
import io
from datetime import datetime, timedelta

from src.Infrastructure.Model.stock_movement_model import StockMovement
from src.Domain.stock_movement import StockMovementDomain
from src.config.data_base import db


class StockMovementService:
    @staticmethod
    def record(movement: StockMovementDomain):
        """Registra uma movimentação na sessão atual SEM commitar.

        O commit fica a cargo do serviço chamador (venda, restock, edição),
        garantindo que a movimentação participe da mesma transação. Se a
        operação de origem falhar e sofrer rollback, o histórico não fica
        com registros órfãos.
        """
        entity = StockMovement(
            product_id=movement.product_id,
            seller_id=movement.seller_id,
            movement_type=movement.movement_type,
            quantity=movement.quantity,
            quantity_before=movement.quantity_before,
            quantity_after=movement.quantity_after,
            reason=movement.reason
        )
        db.session.add(entity)
        return entity

    @staticmethod
    def _apply_period(query, period):
        if period == 'all':
            return query

        now = datetime.now()
        if period == 'today':
            start_date = datetime(now.year, now.month, now.day)
            end_date = start_date + timedelta(days=1)
        elif period == 'week':
            start_date = now - timedelta(days=7)
            end_date = now
        elif period == 'month':
            start_date = datetime(now.year, now.month, 1)
            end_date = now
        else:
            return query

        return query.filter(
            StockMovement.created_at >= start_date,
            StockMovement.created_at < end_date
        )

    @staticmethod
    def get_movements(seller_id, product_id=None, movement_type=None, period='all'):
        try:
            query = StockMovement.query.filter_by(seller_id=seller_id)

            if product_id:
                query = query.filter_by(product_id=product_id)
            if movement_type:
                query = query.filter_by(movement_type=movement_type)

            query = StockMovementService._apply_period(query, period)

            movements = query.order_by(StockMovement.created_at.desc()).all()
            return [m.to_dict() for m in movements]
        except Exception:
            return None

    @staticmethod
    def _sanitize_csv(value):
        """Mitiga CSV injection: campos que começam com = + - @ podem ser
        interpretados como fórmula pelo Excel/Sheets. Prefixamos com aspas."""
        text = "" if value is None else str(value)
        if text and text[0] in ('=', '+', '-', '@'):
            return "'" + text
        return text

    @staticmethod
    def to_csv(movements):
        output = io.StringIO()
        writer = csv.writer(output, delimiter=';')

        header = [
            "ID", "Data", "Produto (ID)", "Tipo",
            "Quantidade", "Estoque Antes", "Estoque Depois", "Origem"
        ]
        writer.writerow(header)

        for m in movements:
            writer.writerow([
                m.get("id"),
                m.get("created_at"),
                m.get("product_id"),
                StockMovementService._sanitize_csv(m.get("movement_type")),
                m.get("quantity"),
                m.get("quantity_before"),
                m.get("quantity_after"),
                StockMovementService._sanitize_csv(m.get("reason"))
            ])

        return output.getvalue()
