import boto3
from pydantic import BaseModel, Field
from typing import Literal
from datetime import date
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

def lambda_handler(event, context):
    dynamodb = boto3.resource('dynamodb')
    table = dynamodb.Table('ventas')
    response = table.scan()
    items = response['Items']
    num_reg = response['Count']

    # Validar y convertir cada item a instancia de Venta
    ventas_validadas = []
    errores = []

    for item in items:
        try:
            # Convertir fecha y total si vienen como string
            item['fecha'] = date.fromisoformat(item['fecha']) if isinstance(item['fecha'], str) else item['fecha']
            item['total'] = Decimal(str(item['total'])) if not isinstance(item['total'], Decimal) else item['total']
            venta = Venta(**item)
            ventas_validadas.append(venta.model_dump())
        except Exception as e:
            errores.append({'item': item, 'error': str(e)})

    return {
        'statusCode': 200,
        'num_reg': num_reg,
        'ventas': ventas_validadas,
        'errores': errores  # opcional: para depurar registros mal formateados
    }
