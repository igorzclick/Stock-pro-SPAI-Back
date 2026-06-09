class StockMovementDomain:
    # Tipos de movimentação permitidos
    ENTRADA = "ENTRADA"  # reposição de estoque ou criação de produto
    SAIDA = "SAIDA"      # baixa por venda
    AJUSTE = "AJUSTE"    # alteração manual da quantidade (edição do produto)

    VALID_TYPES = (ENTRADA, SAIDA, AJUSTE)

    def __init__(self, product_id, seller_id, movement_type, quantity,
                 quantity_before, quantity_after, reason=None):
        self.product_id = product_id
        self.seller_id = seller_id
        self.movement_type = movement_type
        self.quantity = quantity
        self.quantity_before = quantity_before
        self.quantity_after = quantity_after
        self.reason = reason

    def to_dict(self):
        return {
            "product_id": self.product_id,
            "seller_id": self.seller_id,
            "movement_type": self.movement_type,
            "quantity": self.quantity,
            "quantity_before": self.quantity_before,
            "quantity_after": self.quantity_after,
            "reason": self.reason
        }
