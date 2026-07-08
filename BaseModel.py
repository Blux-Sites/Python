from typing import List, Optional, Union
from pydantic import BaseModel


class BrawlerSearch(BaseModel):
    name: str
    rarity: str
    hp: Union[str, int]
    attack_damage: Union[str, int]
    super_damage: Union[str, int]
    mechanics: str
    hypercharge: str
    note: Optional[str] = None

    model_config = {"extra": "ignore"}


class BrawlerDataset(BaseModel):
    brawlers: List[BrawlerSearch]
