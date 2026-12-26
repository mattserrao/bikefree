"""Where the cable car runs: from the chalet above the fall, over the ladder, to the lake (nearer than in life, where it starts five kilometres down the road)."""
from . import plan, way
LINE = [way.at(23430, 47), plan.ll(*plan.fall(-520, 60)), way.at(30030, -52)]
