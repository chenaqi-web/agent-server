from typing import Any, Optional

from fastapi import status
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field


class ResponseModel(BaseModel):
    code: int = Field(..., description="与 HTTP 状态码一致")
    msg: str = Field("", description="响应消息")
    data: Optional[Any] = Field(None, description="响应数据")


def api_response(
    code: int = status.HTTP_200_OK,
    msg: str = "success",
    data: Any = None,
) -> JSONResponse:
    """统一返回 code / msg / data；code 与 HTTP status 一致，无业务自定义错误码。"""
    http_status = code if code >= 100 else status.HTTP_200_OK
    return JSONResponse(
        status_code=http_status,
        content=ResponseModel(code=http_status, msg=msg, data=data).model_dump(exclude_none=False),
    )
