class SaleDomain:
    def __init__(self, seller_id, product_id, quantity, price, is_active = True):
        self.seller_id = seller_id
        self.product_id = product_id
        self.quantity = quantity
        self.price = price
        self.is_active = is_active

    def to_dict(self):
        return {
            "seller_id": self.seller_id,
            "product_id": self.product_id,
            "quantity": self.quantity,
            "price": self.price,
            "is_active": self.is_active
        }
