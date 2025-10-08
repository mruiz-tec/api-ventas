import boto3
from datetime import date
from decimal import Decimal
from typing import Literal
from pydantic import BaseModel, Field
import json

# Modelo de datos
class Venta(BaseModel):
    venta_id: str = Field(..., description="Identificador único de la venta", example="V001")
    fecha: date = Field(..., description="Fecha de la venta", example="2025-10-04")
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
    # Parsear y validar entrada
    try:
        body = json.loads(event['body']) if isinstance(event['body'], str) else event['body']
        venta = Venta(**body)
    except Exception as e:
        return {
            'statusCode': 400,
            'error': f'Error de validación: {str(e)}'
        }

    # Convertir a dict compatible con DynamoDB
    venta_dict = venta.model_dump()
    venta_dict['fecha'] = venta.fecha.isoformat()  # DynamoDB no acepta objetos date
    venta_dict['total'] = float(venta.total)       # DynamoDB no acepta Decimal directamente

    # Guardar en DynamoDB
    dynamodb = boto3.resource('dynamodb')
    table = dynamodb.Table('ventas')
    response = table.put_item(Item=venta_dict)

    return {
        'statusCode': 200,
        'message': 'Venta registrada exitosamente',
        'response': response
    }