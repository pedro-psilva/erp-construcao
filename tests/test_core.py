"""
Testes para o módulo core
Testa exceções, interfaces, classes base e decoradores
"""

import unittest
import time
from datetime import datetime
from unittest.mock import Mock, patch

from core.exceptions import *
from core.base import *
from core.decorators import *


class TestExceptions(unittest.TestCase):
    """Testa sistema de exceções"""
    
    def test_erp_exception_base(self):
        """Testa exceção base"""
        exc = ERPException("Teste", "ERR001", {"key": "value"})
        
        self.assertEqual(exc.message, "Teste")
        self.assertEqual(exc.error_code, "ERR001")
        self.assertEqual(exc.details, {"key": "value"})
        
        # Teste conversão para dict
        exc_dict = exc.to_dict()
        self.assertEqual(exc_dict["type"], "ERPException")
        self.assertEqual(exc_dict["message"], "Teste")
    
    def test_validation_error(self):
        """Testa erro de validação"""
        exc = ValidationError("Campo inválido", "nome")
        
        self.assertEqual(exc.message, "Campo inválido")
        self.assertEqual(exc.field, "nome")
        self.assertEqual(exc.error_code, "VALIDATION_ERROR")
    
    def test_database_error(self):
        """Testa erro de banco de dados"""
        exc = DatabaseError("Erro SQL", "SELECT")
        
        self.assertEqual(exc.message, "Erro SQL")
        self.assertEqual(exc.operation, "SELECT")
        self.assertEqual(exc.error_code, "DATABASE_ERROR")
    
    def test_business_logic_error(self):
        """Testa erro de lógica de negócio"""
        exc = BusinessLogicError("Regra violada", "ESTOQUE_MINIMO")
        
        self.assertEqual(exc.message, "Regra violada")
        self.assertEqual(exc.business_rule, "ESTOQUE_MINIMO")
        self.assertEqual(exc.error_code, "BUSINESS_LOGIC_ERROR")
    
    def test_insufficient_stock_error(self):
        """Testa erro de estoque insuficiente"""
        exc = InsufficientStockError("Produto A", 10, 5)
        
        self.assertEqual(exc.product_name, "Produto A")
        self.assertEqual(exc.requested, 10)
        self.assertEqual(exc.available, 5)
        self.assertIn("insuficiente", exc.message)


class TestBaseModel(unittest.TestCase):
    """Testa modelo base"""
    
    def test_model_creation(self):
        """Testa criação de modelo"""
        model = BaseModel()
        
        self.assertIsNotNone(model.id)
        self.assertIsInstance(model.created_at, datetime)
        self.assertEqual(model.version, 1)
    
    def test_model_touch(self):
        """Testa atualização de timestamp"""
        model = BaseModel()
        original_updated = model.updated_at
        original_version = model.version
        
        time.sleep(0.01)  # Garantir diferença de tempo
        model.touch()
        
        self.assertGreater(model.updated_at, original_updated)
        self.assertEqual(model.version, original_version + 1)
    
    def test_model_to_dict(self):
        """Testa conversão para dicionário"""
        model = BaseModel()
        model_dict = model.to_dict()
        
        self.assertIn("id", model_dict)
        self.assertIn("created_at", model_dict)
        self.assertIn("version", model_dict)
    
    def test_model_from_dict(self):
        """Testa criação a partir de dicionário"""
        data = {
            "id": "test-id",
            "created_at": datetime.now().isoformat(),
            "version": 2
        }
        
        model = BaseModel.from_dict(data)
        
        self.assertEqual(model.id, "test-id")
        self.assertEqual(model.version, 2)


class TestBaseValidator(unittest.TestCase):
    """Testa validador base"""
    
    def setUp(self):
        self.validator = BaseValidator()
    
    def test_required_validation(self):
        """Testa validação de campo obrigatório"""
        # Campo vazio
        self.assertFalse(self.validator.validate_required("", "nome"))
        self.assertTrue(self.validator.has_errors())
        
        # Campo preenchido
        self.validator.clear_errors()
        self.assertTrue(self.validator.validate_required("João", "nome"))
        self.assertFalse(self.validator.has_errors())
    
    def test_length_validation(self):
        """Testa validação de comprimento"""
        # Muito curto
        self.assertFalse(self.validator.validate_length("ab", "nome", min_length=3))
        self.assertTrue(self.validator.has_errors())
        
        # Muito longo
        self.validator.clear_errors()
        self.assertFalse(self.validator.validate_length("abcdefghij", "nome", max_length=5))
        self.assertTrue(self.validator.has_errors())
        
        # Comprimento válido
        self.validator.clear_errors()
        self.assertTrue(self.validator.validate_length("João", "nome", min_length=2, max_length=10))
        self.assertFalse(self.validator.has_errors())
    
    def test_range_validation(self):
        """Testa validação de faixa"""
        # Muito baixo
        self.assertFalse(self.validator.validate_range(5, "preco", min_value=10))
        self.assertTrue(self.validator.has_errors())
        
        # Muito alto
        self.validator.clear_errors()
        self.assertFalse(self.validator.validate_range(100, "preco", max_value=50))
        self.assertTrue(self.validator.has_errors())
        
        # Valor válido
        self.validator.clear_errors()
        self.assertTrue(self.validator.validate_range(25, "preco", min_value=10, max_value=50))
        self.assertFalse(self.validator.has_errors())
    
    def test_pattern_validation(self):
        """Testa validação de padrão"""
        # Padrão inválido
        self.assertFalse(self.validator.validate_pattern("abc", "codigo", r"^\d+$"))
        self.assertTrue(self.validator.has_errors())
        
        # Padrão válido
        self.validator.clear_errors()
        self.assertTrue(self.validator.validate_pattern("123", "codigo", r"^\d+$"))
        self.assertFalse(self.validator.has_errors())


class TestBaseCache(unittest.TestCase):
    """Testa cache base"""
    
    def setUp(self):
        self.cache = BaseCache(default_ttl=1)  # 1 segundo para testes
    
    def test_cache_set_get(self):
        """Testa armazenamento e recuperação"""
        # Armazenar
        self.assertTrue(self.cache.set("key1", "value1"))
        
        # Recuperar
        self.assertEqual(self.cache.get("key1"), "value1")
    
    def test_cache_expiration(self):
        """Testa expiração do cache"""
        # Armazenar com TTL curto
        self.cache.set("key1", "value1", ttl=1)
        
        # Deve estar disponível
        self.assertEqual(self.cache.get("key1"), "value1")
        
        # Aguardar expiração
        time.sleep(1.1)
        
        # Deve ter expirado
        self.assertIsNone(self.cache.get("key1"))
    
    def test_cache_delete(self):
        """Testa remoção do cache"""
        self.cache.set("key1", "value1")
        self.assertTrue(self.cache.delete("key1"))
        self.assertIsNone(self.cache.get("key1"))
    
    def test_cache_clear(self):
        """Testa limpeza do cache"""
        self.cache.set("key1", "value1")
        self.cache.set("key2", "value2")
        
        self.assertTrue(self.cache.clear())
        self.assertIsNone(self.cache.get("key1"))
        self.assertIsNone(self.cache.get("key2"))
    
    def test_cache_exists(self):
        """Testa verificação de existência"""
        self.assertFalse(self.cache.exists("key1"))
        
        self.cache.set("key1", "value1")
        self.assertTrue(self.cache.exists("key1"))


class TestDecorators(unittest.TestCase):
    """Testa decoradores"""
    
    def test_validate_input_decorator(self):
        """Testa decorador de validação"""
        def is_positive(x):
            return x > 0
        
        @validate_input(value=is_positive)
        def test_func(value):
            return value * 2
        
        # Valor válido
        self.assertEqual(test_func(5), 10)
        
        # Valor inválido
        with self.assertRaises(ValidationError):
            test_func(-1)
    
    def test_log_operation_decorator(self):
        """Testa decorador de logging"""
        @log_operation("test_operation")
        def test_func(x, y):
            return x + y
        
        # Deve executar sem erro
        result = test_func(2, 3)
        self.assertEqual(result, 5)
    
    def test_retry_on_failure_decorator(self):
        """Testa decorador de retry"""
        call_count = 0
        
        @retry_on_failure(max_attempts=3, delay=0.1)
        def failing_func():
            nonlocal call_count
            call_count += 1
            if call_count < 3:
                raise ValueError("Temporary error")
            return "success"
        
        # Deve eventualmente ter sucesso
        result = failing_func()
        self.assertEqual(result, "success")
        self.assertEqual(call_count, 3)
    
    def test_cache_result_decorator(self):
        """Testa decorador de cache"""
        call_count = 0
        
        @cache_result(ttl=60)
        def expensive_func(x):
            nonlocal call_count
            call_count += 1
            return x * 2
        
        # Primeira chamada
        result1 = expensive_func(5)
        self.assertEqual(result1, 10)
        self.assertEqual(call_count, 1)
        
        # Segunda chamada (deve usar cache)
        result2 = expensive_func(5)
        self.assertEqual(result2, 10)
        self.assertEqual(call_count, 1)  # Não deve ter chamado novamente
    
    def test_rate_limit_decorator(self):
        """Testa decorador de rate limiting"""
        @rate_limit(calls_per_second=2)
        def test_func():
            return time.time()
        
        start_time = time.time()
        
        # Fazer 3 chamadas rapidamente
        test_func()
        test_func()
        test_func()
        
        end_time = time.time()
        
        # Deve ter levado pelo menos 1 segundo (2 calls per second)
        self.assertGreaterEqual(end_time - start_time, 0.5)
    
    def test_audit_operation_decorator(self):
        """Testa decorador de auditoria"""
        @audit_operation("CREATE", "PRODUCT")
        def create_product(name):
            return f"Product: {name}"
        
        # Deve executar sem erro
        result = create_product("Test Product")
        self.assertEqual(result, "Product: Test Product")
    
    def test_deprecated_decorator(self):
        """Testa decorador de deprecated"""
        @deprecated("Use new_function instead", "2.0")
        def old_function():
            return "old"
        
        # Deve executar mas gerar warning
        with self.assertWarns(DeprecationWarning):
            result = old_function()
            self.assertEqual(result, "old")
    
    def test_singleton_decorator(self):
        """Testa decorador singleton"""
        @singleton
        class TestSingleton:
            def __init__(self):
                self.value = 42
        
        # Criar duas instâncias
        instance1 = TestSingleton()
        instance2 = TestSingleton()
        
        # Devem ser a mesma instância
        self.assertIs(instance1, instance2)
        self.assertEqual(instance1.value, 42)
    
    def test_memoize_decorator(self):
        """Testa decorador de memoização"""
        call_count = 0
        
        @memoize
        def fibonacci(n):
            nonlocal call_count
            call_count += 1
            
            if n <= 1:
                return n
            return fibonacci(n-1) + fibonacci(n-2)
        
        # Calcular fibonacci(10)
        result = fibonacci(10)
        self.assertEqual(result, 55)
        
        # Deve ter usado memoização
        self.assertLess(call_count, 20)  # Sem memoização seria muito mais


if __name__ == '__main__':
    unittest.main()
