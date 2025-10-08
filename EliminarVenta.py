import boto3
import json

def lambda_handler(event, context):
    # Entrada
    body = json.loads(event['body']) if isinstance(event['body'], str) else event['body']
    venta_id = body['venta_id']

    # Proceso
    dynamodb = boto3.resource('dynamodb')
    table = dynamodb.Table('ventas')
    response = table.delete_item(
        Key={
            'venta_id': venta_id  # Clave primaria correcta
        }
    )

    # Salida
    return {
        'statusCode': 200,
        'message': 'Venta eliminada correctamente',
        'response': response
    }
