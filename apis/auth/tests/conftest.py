# pytest configuration file to filter passlib crypt deprecation warning
import warnings
warnings.filterwarnings(
    "ignore",
    category=DeprecationWarning,
    message="'crypt' is deprecated and slated for removal in Python 3.13"
)
