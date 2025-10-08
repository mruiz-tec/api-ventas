import boto3
from decimal import Decimal
import json

def lambda_handler(event, context):
    # Entrada
    body = json.loads(event['body']) if isinstance(event['body'], str) else event['body']
    venta_id = body['venta_id']
    datos = body['datos']  # dict con los campos a actualizar

    # Conversión de tipos si es necesario
    if 'total' in datos:
        datos['total'] = float(datos['total'])  # DynamoDB no acepta Decimal directamente

    # Construir expresión de actualización dinámica
    update_expr = "SET " + ", ".join([f"{k}=:{k}" for k in datos.keys()])
    expr_attr_values = {f":{k}": v for k, v in datos.items()}

    # Proceso
    dynamodb = boto3.resource('dynamodb')
    table = dynamodb.Table('ventas')
    response = table.update_item(
        Key={'venta_id': venta_id},
        UpdateExpression=update_expr,
        ExpressionAttributeValues=expr_attr_values,
        ReturnValues="UPDATED_NEW"
    )

    # Salida
    return {
        'statusCode': 200,
        'message': 'Venta actualizada correctamente',
        'updated_fields': response.get('Attributes', {})
    }
