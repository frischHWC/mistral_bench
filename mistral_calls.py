from mistralai import Mistral
from mistralai.models import UserMessage


def initiate_client(api_key, endpoint):
    client = Mistral(api_key=api_key, server_url=endpoint)
    return client


async def async_lechat_call(question, model, client):
    return await client.chat.complete_async(
        model=model,
        messages=[UserMessage(content=question)],
    )

def async_ocr(file_content, model, client):
    return  client.ocr.process(
        model=model,
        document={
            "type": "document_url",
            "document_url": f"data:application/pdf;base64,{file_content}"
        },
        include_image_base64=True
    )
