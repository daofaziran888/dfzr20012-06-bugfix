"""通用接口契约；模块字段由领域服务持有，不再为每个模块复制一份模型类。"""
from __future__ import annotations

from typing import Any, Generic, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class PageResult(BaseModel, Generic[T]):
    items: list[T]
    total: int
    page: int = 1
    size: int = 20


class ActionResult(BaseModel):
    ok: bool
    message: str
    entry: dict[str, Any] | None = None


class EntryPayload(BaseModel):
    values: dict[str, Any] = Field(default_factory=dict)
    remark: str | None = None


class ActionPayload(BaseModel):
    action: str
    remark: str | None = None
    # 办理上下文：从哪个实际打开的合同/版本发起（稳定合同 id），以及办理人
    contract_id: int | None = None
    actor: str | None = None
    context: dict[str, Any] | None = None


class RecoverPayload(BaseModel):
    """旧风险登记请求恢复入口：动作固定为「恢复登记」，只需合同上下文。"""

    contract_id: int | None = None
    actor: str | None = None
    request_no: str | None = None
    context: dict[str, Any] | None = None
