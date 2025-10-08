import boto3
from pydantic import BaseModel, Field
from typing import Literal
from datetime import date, datetime
from decimal import Decimal
import json

# Modelo de datos
class Venta(BaseModel):
    venta_id: str = Field(..., example="V001")
    fecha: date = Field(..., example="2025-10-04")
    turno: Literal["mañana", "tarde", "noche"]
    codigo_articulo: str
    descripcion_articulo: str
    unidades_total_articulo: int
    categoria_articulo: str
    origen_pedido: Literal["SALON", "RAPPI", "PARA LLEVAR", "APP"]
    medio_pago: Literal["EFECTIVO", "TARJETA", "YAPE", "PLIN"]
    tienda_id: str
    nombre_tienda: str
    total: Decimal
    documento: Literal["Boleta", "Factura"]

# --- Serializador seguro para JSON ---
class CustomEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, (date, datetime)):
            return obj.isoformat()
        if isinstance(obj, Decimal):
            return float(obj)
        return super().default(obj)

def lambda_handler(event, context):
    dynamodb = boto3.resource('dynamodb')
    table = dynamodb.Table('ventas')
    response = table.scan()
    items = response['Items']
    num_reg = response['Count']

    ventas_validadas = []
    errores = []

    for item in items:
        try:
            if isinstance(item.get('fecha'), str):
                item['fecha'] = date.fromisoformat(item['fecha'])
            if not isinstance(item.get('total'), Decimal):
                item['total'] = Decimal(str(item['total']))
            venta = Venta(**item)
            ventas_validadas.append(venta.model_dump())
        except Exception as e:
            errores.append({'item': item, 'error': str(e)})

    # ✅ Serializa todo correctamente a JSON
    body = json.dumps(
        {
            'num_reg': num_reg,
            'ventas': ventas_validadas,
            'errores': errores
        },
        cls=CustomEncoder
    )

    return {
        'statusCode': 200,
        'body': body,
        'headers': {'Content-Type': 'application/json'}
    }
