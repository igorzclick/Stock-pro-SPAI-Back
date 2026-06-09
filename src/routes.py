from flask_jwt_extended import jwt_required, get_jwt_identity, create_access_token
from flask import jsonify, make_response, request

from src.Application.Controllers.auth_controller import AuthController
from src.Application.Controllers.seller_controller import SellerController
from src.Application.Controllers.user_controller import UserController
from src.Application.Controllers.product_controller import ProductController
from src.Application.Controllers.sale_controller import SaleController
from src.Application.Controllers.stock_movement_controller import StockMovementController
from src.Application.Dto.seller_dto import SellerRegisterSchema
from src.config.data_base import db

def init_routes(app):
    @app.route('/api', methods=['GET'])
    def health():
        return make_response(jsonify({
            "mensagem": "API - OK; Docker - Up"}), 200)

    @app.route('/user', methods=['POST'])
    def register_user():
        return UserController.register_user()

    @app.route('/auth/login', methods=['POST'])
    def login():
        return AuthController.login()

    @app.route('/auth/logout', methods=['POST'])
    @jwt_required()
    def logout():
        return AuthController.logout()

    @app.route('/seller/register', methods=['POST'])
    def register_seller():
        data = request.get_json()
        errors = SellerRegisterSchema().validate(data)
        if errors:
            return make_response(jsonify(errors), 400)
        return SellerController.register_seller(data)

    @app.route("/auth/refresh", methods=["POST"])
    @jwt_required(refresh=True)
    def refresh():
        return jsonify(access_token=create_access_token(identity=str(get_jwt_identity())))

    @app.route("/product", methods=['POST'])
    @jwt_required()
    def create_product():
        user_id = get_jwt_identity()
        if not user_id:
            return make_response(jsonify({"message": "Access denied. You must be logged in to create a product."}), 403)
        data = request.get_json()
        return ProductController.create_product(data)
    
    @app.route("/product", methods=['GET'])
    @jwt_required()
    def get_all_products():
        user_id = get_jwt_identity()
        if not user_id:
            return make_response(jsonify({"message": "Access denied. You must be logged in to retrieve products."}), 403)
        return ProductController.get_all_products()

    @app.route("/product/<int:product_id>", methods=['GET'])
    @jwt_required()
    def get_product_by_id(product_id):
        user_id = get_jwt_identity()
        if not user_id:
            return make_response(jsonify({"message": "Access denied. You must be logged in to retrieve products."}), 403)
        return ProductController.get_product_by_id(product_id)
    
    @app.route("/product/<int:product_id>", methods=['PUT'])
    @jwt_required()
    def update_product(product_id):
        user_id = get_jwt_identity()
        if not user_id:
            return make_response(jsonify({"message": "Access denied. You must be logged in to update a product."}), 403)
        data = request.get_json()
        return ProductController.update_product(data, product_id)
    
    @app.route("/product/<int:product_id>", methods=['DELETE'])
    @jwt_required()
    def delete_product(product_id):
        user_id = get_jwt_identity()
        if not user_id:
            return make_response(jsonify({"message": "Access denied. You must be logged in to delete a product."}), 403)
        return ProductController.delete_product(product_id)

    @app.route("/product/low-stock", methods=['GET'])
    @jwt_required()
    def get_low_stock_products():
        user_id = get_jwt_identity()
        if not user_id:
            return make_response(jsonify({"message": "Access denied. You must be logged in to retrieve low-stock products."}), 403)
        return ProductController.get_low_stock_products()

    @app.route("/product/<int:product_id>/restock", methods=['PATCH'])
    @jwt_required()
    def restock_product(product_id):
        user_id = get_jwt_identity()
        if not user_id:
            return make_response(jsonify({"message": "Access denied. You must be logged in to restock a product."}), 403)
        data = request.get_json()
        return ProductController.restock_product(data, product_id)

    @app.route("/sale", methods=['POST'])
    @jwt_required()
    def create_sale():
        user_id = get_jwt_identity()
        if not user_id:
            return make_response(jsonify({"message": "Access denied. You must be logged in to create a sale."}), 403)
        data = request.get_json()
        return SaleController.create_sale(data)

    @app.route("/sale", methods=['GET'])
    @jwt_required()
    def get_all_sales():
        user_id = get_jwt_identity()
        if not user_id:
            return make_response(jsonify({"message": "Access denied. You must be logged in to retrieve sales."}), 403)
        return SaleController.get_all_sales()

    @app.route("/sale/top-products", methods=['GET'])
    @jwt_required()
    def get_top_selling_products():
        user_id = get_jwt_identity()
        if not user_id:
            return make_response(jsonify({"message": "Access denied. You must be logged in to retrieve top selling products."}), 403)
        return SaleController.get_top_selling_products()

    @app.route("/sale/summary", methods=['GET'])
    @jwt_required()
    def get_sales_summary():
        user_id = get_jwt_identity()
        if not user_id:
            return make_response(jsonify({"message": "Access denied. You must be logged in to retrieve the sales summary."}), 403)
        return SaleController.get_sales_summary()

    @app.route("/sale/dashboard-metrics", methods=['GET'])
    @jwt_required()
    def get_dashboard_metrics():
        user_id = get_jwt_identity()
        if not user_id:
            return make_response(jsonify({"message": "Access denied. You must be logged in to retrieve the dashboard metrics."}), 403)
        return SaleController.get_dashboard_metrics()

    @app.route("/sale/<int:sale_id>", methods=['GET'])
    @jwt_required()
    def get_sale_by_id(sale_id):
        user_id = get_jwt_identity()
        if not user_id:
            return make_response(jsonify({"message": "Access denied. You must be logged in to retrieve a sale."}), 403)
        return SaleController.get_sale_by_id(sale_id)

    @app.route("/sale/<int:sale_id>", methods=['PUT'])
    @jwt_required()
    def update_sale(sale_id):
        user_id = get_jwt_identity()
        if not user_id:
            return make_response(jsonify({"message": "Access denied. You must be logged in to update a sale."}), 403)
        data = request.get_json()
        return SaleController.update_sale(data, sale_id)

    @app.route("/sale/<int:sale_id>", methods=['DELETE'])
    @jwt_required()
    def delete_sale(sale_id):
        user_id = get_jwt_identity()
        if not user_id:
            return make_response(jsonify({"message": "Access denied. You must be logged in to delete a sale."}), 403)
        return SaleController.delete_sale(sale_id)

    @app.route("/sale/<int:sale_id>/toggle-active", methods=['PATCH'])
    @jwt_required()
    def toggle_active_sale(sale_id):
        user_id = get_jwt_identity()
        if not user_id:
            return make_response(jsonify({"message": "Access denied. You must be logged in to toggle a sale."}), 403)
        return SaleController.toggle_active_sale(sale_id)

    @app.route("/stock-movement", methods=['GET'])
    @jwt_required()
    def get_stock_movements():
        user_id = get_jwt_identity()
        if not user_id:
            return make_response(jsonify({"message": "Access denied. You must be logged in to retrieve stock movements."}), 403)
        return StockMovementController.get_movements()

    @app.route("/stock-movement/export", methods=['GET'])
    @jwt_required()
    def export_stock_movements():
        user_id = get_jwt_identity()
        if not user_id:
            return make_response(jsonify({"message": "Access denied. You must be logged in to export stock movements."}), 403)
        return StockMovementController.export_movements()
