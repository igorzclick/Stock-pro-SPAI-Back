from src.Infrastructure.Model.product_model import Product
from src.config.data_base import db
from src.Domain.product import ProductDomain
from src.Application.Service.stock_movement_service import StockMovementService
from src.Domain.stock_movement import StockMovementDomain
from flask_jwt_extended import get_jwt_identity

class ProductService:
    @staticmethod
    def create_product(new_product):
        try:
            if Product.query.filter_by(name = new_product.name).first():
                return None, "Product already exists"
                    
            product = Product(
                seller_id = new_product.seller_id,
                name = new_product.name,
                price = new_product.price,
                quantity = new_product.quantity,
                img = new_product.img,
                status = "Ativo"
            )

            db.session.add(product)
            db.session.flush()  # garante product.id para a FK da movimentação

            initial_qty = int(product.quantity or 0)
            if initial_qty > 0:
                StockMovementService.record(StockMovementDomain(
                    product_id=product.id,
                    seller_id=product.seller_id,
                    movement_type=StockMovementDomain.ENTRADA,
                    quantity=initial_qty,
                    quantity_before=0,
                    quantity_after=initial_qty,
                    reason="Estoque inicial do produto"
                ))

            db.session.commit()
            return product, None
        except Exception as e:
            db.session.rollback()
            return None, str(e)

    @staticmethod
    def get_all_products():
        try:
            products = Product.query.all()
            return [product.to_dict() for product in products]
        except Exception as e:
            return None
        
    @staticmethod
    def get_product_by_id(product_id):
        try:
            product = Product.query.filter_by(id=product_id).first()
            return product.to_dict()
        except Exception as e:
            return None
        
    @staticmethod
    def update_product(product_id, product_domain):
        try:
            product = Product.query.filter_by(id=product_id).first()
            if not product:
                return None, "Product not found"

            quantity_before = int(product.quantity or 0)

            product.name = product_domain.name
            product.price = product_domain.price
            product.quantity = product_domain.quantity
            product.img = product_domain.img

            if product_domain.quantity == 0:
                product.status = "Inativo"
            else:
                product.status = product_domain.status

            # Registra ajuste manual apenas quando a quantidade muda
            quantity_after = int(product.quantity or 0)
            if quantity_after != quantity_before:
                StockMovementService.record(StockMovementDomain(
                    product_id=product.id,
                    seller_id=product.seller_id,
                    movement_type=StockMovementDomain.AJUSTE,
                    quantity=abs(quantity_after - quantity_before),
                    quantity_before=quantity_before,
                    quantity_after=quantity_after,
                    reason="Ajuste manual na edição do produto"
                ))

            db.session.commit()
            return product, None
        except Exception as e:
            db.session.rollback()
            return None, str(e)
        
    @staticmethod
    def delete_product(product_id):
        try:
            product = Product.query.filter_by(id=product_id).first()

            if not product:
                return None, "Product not found"
            
            db.session.delete(product)
            db.session.commit()
            return True, "Product deleted successfully"
        except Exception as e:
            db.session.rollback()
            return None, str(e)
    
    @staticmethod
    def restock_product(product_id, quantity):
        try:
            if quantity is None or int(quantity) <= 0:
                return None, "Quantity must be a positive integer"

            product = Product.query.filter_by(id=product_id).first()
            if not product:
                return None, "Product not found"

            quantity_before = int(product.quantity or 0)
            product.quantity += int(quantity)
            if product.quantity > 0:
                product.status = "Ativo"

            # Registra a entrada de estoque na mesma transação do restock
            StockMovementService.record(StockMovementDomain(
                product_id=product.id,
                seller_id=product.seller_id,
                movement_type=StockMovementDomain.ENTRADA,
                quantity=int(quantity),
                quantity_before=quantity_before,
                quantity_after=int(product.quantity),
                reason="Reposição de estoque"
            ))

            db.session.commit()
            return product, None
        except Exception as e:
            db.session.rollback()
            return None, str(e)

    @staticmethod
    def get_low_stock_products(limit: int = 5, threshold: int = 10):
        try:
            products = (
                Product.query
                .filter(Product.quantity < threshold)
                .order_by(Product.quantity.asc())
                .limit(limit)
                .all()
            )
            return [product.to_dict() for product in products]
        except Exception:
            return []