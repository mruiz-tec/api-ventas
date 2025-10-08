import boto3
from boto3.dynamodb.conditions import Key

def lambda_handler(event, context):
    # Entrada (json)
    venta_id = event['body']['venta_id']
    # Proceso
    dynamodb = boto3.resource('dynamodb')
    table = dynamodb.Table('ventas')
    response = table.query(
        KeyConditionExpression=Key('venta_id').eq(venta_id)
    )
    items = response['Items']
    # Salida (json)
    return {
        'statusCode': 200,
        'response': items
    }
