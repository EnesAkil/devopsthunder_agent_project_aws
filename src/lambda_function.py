import json
import os
import boto3
import logging

# Loglama ayarları
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# DynamoDB kaynağını başlat
dynamodb = boto3.resource('dynamodb')
table_name = os.environ.get('DYNAMODB_TABLE_NAME')

def lambda_handler(event, context):
    if not table_name:
        logger.error("DYNAMODB_TABLE_NAME ortam değişkeni bulunamadı!")
        raise ValueError("DYNAMODB_TABLE_NAME ortam değişkeni bulunamadı!")

    table = dynamodb.Table(table_name)
    processed_records = 0

    for record in event.get('Records', []):
        try:
            # SQS mesaj içeriğini (body) parse et
            message_body = json.loads(record['body'])
            
            # DynamoDB'nin Primary Key'i olarak kullanılacak bir benzersiz ID kontrolü (örneğin 'message_id' veya 'id')
            # Varsayılan SQS messageId'sini fallback olarak kullanıyoruz
            item_id = message_body.get('id', record['messageId'])
            message_body['id'] = item_id

            # Veriyi DynamoDB'ye yaz
            table.put_item(Item=message_body)
            logger.info(f"Başarıyla kaydedildi: ID - {item_id}")
            processed_records += 1

        except json.JSONDecodeError as e:
            logger.error(f"Mesaj JSON formatına dönüştürülemedi: {record['body']}, Hata: {str(e)}")
        except Exception as e:
            logger.error(f"Veri DynamoDB'ye kaydedilirken beklenmeyen bir hata oluştu: {str(e)}")
            # Eğer SQS mesajının başarısız sayılması ve DLQ'ya (varsa) düşmesi isteniyorsa hatayı fırlatın:
            raise e
            
    return {
        'statusCode': 200,
        'body': json.dumps(f'{processed_records} adet kayıt başarıyla işlendi.')
    }
