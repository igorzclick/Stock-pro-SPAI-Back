from src.config.data_base import db


class StockMovement(db.Model):
    __tablename__ = 'stock_movements'
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    seller_id = db.Column(db.Integer, db.ForeignKey('sellers.id'), nullable=False)
    movement_type = db.Column(db.String(20), nullable=False)  # ENTRADA | SAIDA | AJUSTE
    quantity = db.Column(db.Integer, nullable=False)          # delta absoluto movimentado
    quantity_before = db.Column(db.Integer, nullable=False)   # estoque antes da movimentação
    quantity_after = db.Column(db.Integer, nullable=False)    # estoque depois da movimentação
    reason = db.Column(db.String(255), nullable=True)         # descrição/origem do movimento
    created_at = db.Column(db.DateTime, server_default=db.func.now(), nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "product_id": self.product_id,
            "seller_id": self.seller_id,
            "movement_type": self.movement_type,
            "quantity": self.quantity,
            "quantity_before": self.quantity_before,
            "quantity_after": self.quantity_after,
            "reason": self.reason,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }
