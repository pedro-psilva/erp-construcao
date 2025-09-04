"""
Testes para o sistema ERP
Suite completa de testes unitários e de integração
"""

from .test_core import *
from .test_infrastructure import *
from .test_services import *
from .test_integration import *

__all__ = [
    'TestCore',
    'TestInfrastructure', 
    'TestServices',
    'TestIntegration'
]
