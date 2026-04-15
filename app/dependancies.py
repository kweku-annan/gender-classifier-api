from fastapi import Request

async def get_client(request: Request):
    return request.app.state.client