"""File cấu hình của pytest.

Sự tồn tại của file này ở thư mục gốc giúp pytest thêm thư mục gốc vào
``sys.path``, nhờ đó các file test có thể ``import sochitieu`` bình thường.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
