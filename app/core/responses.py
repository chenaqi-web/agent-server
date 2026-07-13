from typing import Any, Optional

from fastapi import status
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field


class ResponseModel(BaseModel):
    code: int = Field(200, description="响应状态码，200 表示成功")
    message: str = Field("", description="响应消息")
    data: Optional[Any] = Field(None, description="响应数据")
    count: Optional[int] = Field(None, description="数据总数")


def api_response(
    code: int = 200,
    message: str = "",
    data: Any = None,
    count: Optional[int] = None,
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content=ResponseModel(
            code=code,
            message=message,
            data=data,
            count=count,
        ).model_dump(exclude_none=True),
    )
