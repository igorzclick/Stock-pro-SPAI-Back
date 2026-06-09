from flask import make_response, jsonify, request
from flask_jwt_extended import get_jwt_identity

from src.Application.Service.stock_movement_service import StockMovementService
from src.Domain.stock_movement import StockMovementDomain


class StockMovementController:
    @staticmethod
    def _parse_filters():
        product_id = request.args.get('product_id', type=int)
        movement_type = request.args.get('type')
        period = request.args.get('period', 'all')

        # Valida o tipo informado contra os tipos conhecidos do domínio
        if movement_type and movement_type not in StockMovementDomain.VALID_TYPES:
            movement_type = None

        return product_id, movement_type, period

    @staticmethod
    def get_movements():
        seller_id = get_jwt_identity()
        product_id, movement_type, period = StockMovementController._parse_filters()

        movements = StockMovementService.get_movements(
            seller_id=seller_id,
            product_id=product_id,
            movement_type=movement_type,
            period=period
        )

        if movements is None:
            return make_response(jsonify({"message": "Could not retrieve stock movements"}), 500)

        return make_response(jsonify({"movements": movements}), 200)

    @staticmethod
    def export_movements():
        seller_id = get_jwt_identity()
        product_id, movement_type, period = StockMovementController._parse_filters()

        movements = StockMovementService.get_movements(
            seller_id=seller_id,
            product_id=product_id,
            movement_type=movement_type,
            period=period
        )

        if movements is None:
            return make_response(jsonify({"message": "Could not export stock movements"}), 500)

        csv_content = StockMovementService.to_csv(movements)

        response = make_response(csv_content)
        response.headers["Content-Type"] = "text/csv; charset=utf-8"
        response.headers["Content-Disposition"] = (
            "attachment; filename=historico_estoque.csv"
        )
        return response
