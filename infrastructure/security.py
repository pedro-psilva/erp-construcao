"""
Sistema avançado de segurança para o ERP
Implementa autenticação, autorização, criptografia e validações de segurança
"""

import hashlib
import secrets
import hmac
import base64
import json
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List, Set
from dataclasses import dataclass
from enum import Enum

from core.interfaces import SecurityInterface
from core.exceptions import AuthenticationError, AuthorizationError, ValidationError
from infrastructure.logging import logger, audit_logger
from config import config


class Permission(Enum):
    """Permissões do sistema"""
    # Produtos
    PRODUCT_READ = "product:read"
    PRODUCT_CREATE = "product:create"
    PRODUCT_UPDATE = "product:update"
    PRODUCT_DELETE = "product:delete"
    
    # Vendas
    SALE_READ = "sale:read"
    SALE_CREATE = "sale:create"
    SALE_UPDATE = "sale:update"
    SALE_DELETE = "sale:delete"
    SALE_FINALIZE = "sale:finalize"
    
    # Relatórios
    REPORT_READ = "report:read"
    REPORT_EXPORT = "report:export"
    
    # Sistema
    SYSTEM_ADMIN = "system:admin"
    SYSTEM_BACKUP = "system:backup"
    SYSTEM_CONFIG = "system:config"
    
    # Auditoria
    AUDIT_READ = "audit:read"


class Role(Enum):
    """Roles do sistema"""
    ADMIN = "admin"
    MANAGER = "manager"
    CASHIER = "cashier"
    VIEWER = "viewer"


@dataclass
class User:
    """Modelo de usuário"""
    id: str
    username: str
    email: str
    role: Role
    permissions: Set[Permission]
    is_active: bool = True
    last_login: Optional[datetime] = None
    failed_login_attempts: int = 0
    locked_until: Optional[datetime] = None
    created_at: datetime = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now()
    
    def is_locked(self) -> bool:
        """Verifica se usuário está bloqueado"""
        if self.locked_until is None:
            return False
        return datetime.now() < self.locked_until
    
    def has_permission(self, permission: Permission) -> bool:
        """Verifica se usuário tem permissão"""
        if not self.is_active or self.is_locked():
            return False
        
        # Admin tem todas as permissões
        if self.role == Role.ADMIN:
            return True
        
        return permission in self.permissions


@dataclass
class Session:
    """Sessão de usuário"""
    id: str
    user_id: str
    token: str
    created_at: datetime
    expires_at: datetime
    ip_address: str
    user_agent: str
    is_active: bool = True
    
    def is_expired(self) -> bool:
        """Verifica se sessão expirou"""
        return datetime.now() > self.expires_at


class PasswordManager:
    """Gerenciador de senhas com hash seguro"""
    
    @staticmethod
    def hash_password(password: str) -> str:
        """Gera hash seguro da senha"""
        # Gerar salt aleatório
        salt = secrets.token_hex(32)
        
        # Hash da senha com salt
        password_hash = hashlib.pbkdf2_hmac(
            'sha256',
            password.encode('utf-8'),
            salt.encode('utf-8'),
            100000  # 100k iterações
        )
        
        # Combinar salt e hash
        return f"{salt}:{password_hash.hex()}"
    
    @staticmethod
    def verify_password(password: str, password_hash: str) -> bool:
        """Verifica senha contra hash"""
        try:
            salt, hash_hex = password_hash.split(':')
            
            # Gerar hash da senha fornecida
            password_hash_verify = hashlib.pbkdf2_hmac(
                'sha256',
                password.encode('utf-8'),
                salt.encode('utf-8'),
                100000
            )
            
            # Comparar hashes
            return hmac.compare_digest(hash_hex, password_hash_verify.hex())
            
        except (ValueError, TypeError):
            return False
    
    @staticmethod
    def generate_secure_password(length: int = 12) -> str:
        """Gera senha segura"""
        import string
        alphabet = string.ascii_letters + string.digits + "!@#$%^&*"
        return ''.join(secrets.choice(alphabet) for _ in range(length))


class TokenManager:
    """Gerenciador de tokens JWT-like"""
    
    def __init__(self, secret_key: str = None):
        self.secret_key = secret_key or secrets.token_hex(32)
    
    def generate_token(self, user_id: str, expires_in: int = 3600) -> str:
        """Gera token de autenticação"""
        payload = {
            'user_id': user_id,
            'iat': datetime.now().timestamp(),
            'exp': (datetime.now() + timedelta(seconds=expires_in)).timestamp()
        }
        
        # Codificar payload
        payload_json = json.dumps(payload, sort_keys=True)
        payload_b64 = base64.urlsafe_b64encode(payload_json.encode()).decode()
        
        # Gerar assinatura
        signature = hmac.new(
            self.secret_key.encode(),
            payload_b64.encode(),
            hashlib.sha256
        ).hexdigest()
        
        return f"{payload_b64}.{signature}"
    
    def verify_token(self, token: str) -> Optional[Dict[str, Any]]:
        """Verifica token e retorna payload"""
        try:
            payload_b64, signature = token.split('.')
            
            # Verificar assinatura
            expected_signature = hmac.new(
                self.secret_key.encode(),
                payload_b64.encode(),
                hashlib.sha256
            ).hexdigest()
            
            if not hmac.compare_digest(signature, expected_signature):
                return None
            
            # Decodificar payload
            payload_json = base64.urlsafe_b64decode(payload_b64.encode()).decode()
            payload = json.loads(payload_json)
            
            # Verificar expiração
            if datetime.now().timestamp() > payload['exp']:
                return None
            
            return payload
            
        except (ValueError, json.JSONDecodeError):
            return None


class SecurityManager(SecurityInterface):
    """
    Gerenciador de segurança do sistema
    """
    
    def __init__(self):
        self.password_manager = PasswordManager()
        self.token_manager = TokenManager()
        self.users: Dict[str, User] = {}
        self.sessions: Dict[str, Session] = {}
        self.user_passwords: Dict[str, str] = {}
        
        # Configurar usuário padrão
        self._create_default_users()
    
    def _create_default_users(self):
        """Cria usuários padrão do sistema"""
        # Usuário admin
        admin_user = User(
            id="admin",
            username="admin",
            email="admin@sistema.com",
            role=Role.ADMIN,
            permissions=set(Permission)
        )
        
        # Usuário operador
        cashier_user = User(
            id="operador",
            username="operador",
            email="operador@sistema.com",
            role=Role.CASHIER,
            permissions={
                Permission.PRODUCT_READ,
                Permission.SALE_READ,
                Permission.SALE_CREATE,
                Permission.SALE_UPDATE,
                Permission.SALE_FINALIZE,
                Permission.REPORT_READ
            }
        )
        
        self.users["admin"] = admin_user
        self.users["operador"] = cashier_user
        
        # Senhas padrão (devem ser alteradas)
        self.user_passwords["admin"] = self.password_manager.hash_password("admin123")
        self.user_passwords["operador"] = self.password_manager.hash_password("operador123")
    
    def authenticate(self, credentials: Dict[str, str]) -> bool:
        """Autentica usuário"""
        username = credentials.get('username')
        password = credentials.get('password')
        
        if not username or not password:
            raise AuthenticationError("Credenciais inválidas")
        
        user = self._get_user_by_username(username)
        if not user:
            raise AuthenticationError("Usuário não encontrado")
        
        # Verificar se usuário está bloqueado
        if user.is_locked():
            raise AuthenticationError("Usuário bloqueado")
        
        # Verificar senha
        stored_password = self.user_passwords.get(user.id)
        if not stored_password or not self.password_manager.verify_password(password, stored_password):
            self._handle_failed_login(user)
            raise AuthenticationError("Senha incorreta")
        
        # Login bem-sucedido
        self._handle_successful_login(user)
        
        # Log de auditoria
        audit_logger.log_user_action(
            user_id=user.id,
            action="LOGIN",
            resource="AUTHENTICATION",
            details={"username": username}
        )
        
        return True
    
    def _get_user_by_username(self, username: str) -> Optional[User]:
        """Busca usuário por username"""
        for user in self.users.values():
            if user.username == username:
                return user
        return None
    
    def _handle_failed_login(self, user: User):
        """Trata tentativa de login falhada"""
        user.failed_login_attempts += 1
        
        # Bloquear usuário após muitas tentativas
        max_attempts = config.get_security_config().max_login_attempts
        if user.failed_login_attempts >= max_attempts:
            user.locked_until = datetime.now() + timedelta(minutes=30)
            
            # Log de segurança
            audit_logger.log_security_event(
                user_id=user.id,
                event_type="USER_LOCKED",
                severity="HIGH",
                details={
                    "failed_attempts": user.failed_login_attempts,
                    "locked_until": user.locked_until.isoformat()
                }
            )
    
    def _handle_successful_login(self, user: User):
        """Trata login bem-sucedido"""
        user.failed_login_attempts = 0
        user.locked_until = None
        user.last_login = datetime.now()
    
    def create_session(self, user_id: str, ip_address: str, user_agent: str) -> str:
        """Cria nova sessão"""
        user = self.users.get(user_id)
        if not user:
            raise AuthenticationError("Usuário não encontrado")
        
        # Gerar token
        session_timeout = config.get_security_config().session_timeout
        token = self.token_manager.generate_token(user_id, session_timeout)
        
        # Criar sessão
        session = Session(
            id=secrets.token_hex(16),
            user_id=user_id,
            token=token,
            created_at=datetime.now(),
            expires_at=datetime.now() + timedelta(seconds=session_timeout),
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        self.sessions[session.id] = session
        
        return token
    
    def validate_session(self, token: str) -> Optional[User]:
        """Valida sessão e retorna usuário"""
        payload = self.token_manager.verify_token(token)
        if not payload:
            return None
        
        user_id = payload.get('user_id')
        user = self.users.get(user_id)
        
        if not user or not user.is_active or user.is_locked():
            return None
        
        return user
    
    def authorize(self, user_id: str, resource: str, action: str) -> bool:
        """Autoriza ação do usuário"""
        user = self.users.get(user_id)
        if not user:
            return False
        
        # Mapear ação para permissão
        permission_map = {
            'product:read': Permission.PRODUCT_READ,
            'product:create': Permission.PRODUCT_CREATE,
            'product:update': Permission.PRODUCT_UPDATE,
            'product:delete': Permission.PRODUCT_DELETE,
            'sale:read': Permission.SALE_READ,
            'sale:create': Permission.SALE_CREATE,
            'sale:update': Permission.SALE_UPDATE,
            'sale:delete': Permission.SALE_DELETE,
            'sale:finalize': Permission.SALE_FINALIZE,
            'report:read': Permission.REPORT_READ,
            'report:export': Permission.REPORT_EXPORT,
            'system:admin': Permission.SYSTEM_ADMIN,
            'system:backup': Permission.SYSTEM_BACKUP,
            'system:config': Permission.SYSTEM_CONFIG,
            'audit:read': Permission.AUDIT_READ
        }
        
        permission = permission_map.get(f"{resource}:{action}")
        if not permission:
            return False
        
        return user.has_permission(permission)
    
    def encrypt(self, data: str) -> str:
        """Criptografa dados sensíveis"""
        if not config.get_security_config().encrypt_sensitive_data:
            return data
        
        # Implementação simples de criptografia
        # Em produção, usar biblioteca como cryptography
        key = self.token_manager.secret_key.encode()
        data_bytes = data.encode()
        
        # XOR simples (não seguro para produção)
        encrypted = bytes(a ^ b for a, b in zip(data_bytes, key * (len(data_bytes) // len(key) + 1)))
        
        return base64.b64encode(encrypted).decode()
    
    def decrypt(self, encrypted_data: str) -> str:
        """Descriptografa dados sensíveis"""
        if not config.get_security_config().encrypt_sensitive_data:
            return encrypted_data
        
        try:
            encrypted_bytes = base64.b64decode(encrypted_data.encode())
            key = self.token_manager.secret_key.encode()
            
            # XOR simples (não seguro para produção)
            decrypted = bytes(a ^ b for a, b in zip(encrypted_bytes, key * (len(encrypted_bytes) // len(key) + 1)))
            
            return decrypted.decode()
            
        except Exception:
            return encrypted_data
    
    def change_password(self, user_id: str, old_password: str, new_password: str) -> bool:
        """Altera senha do usuário"""
        user = self.users.get(user_id)
        if not user:
            return False
        
        # Verificar senha atual
        stored_password = self.user_passwords.get(user_id)
        if not self.password_manager.verify_password(old_password, stored_password):
            return False
        
        # Validar nova senha
        if not self._validate_password(new_password):
            return False
        
        # Atualizar senha
        self.user_passwords[user_id] = self.password_manager.hash_password(new_password)
        
        # Log de auditoria
        audit_logger.log_user_action(
            user_id=user_id,
            action="PASSWORD_CHANGE",
            resource="USER",
            resource_id=user_id
        )
        
        return True
    
    def _validate_password(self, password: str) -> bool:
        """Valida força da senha"""
        min_length = config.get_security_config().password_min_length
        
        if len(password) < min_length:
            return False
        
        # Verificar complexidade
        has_upper = any(c.isupper() for c in password)
        has_lower = any(c.islower() for c in password)
        has_digit = any(c.isdigit() for c in password)
        has_special = any(c in "!@#$%^&*()_+-=[]{}|;:,.<>?" for c in password)
        
        return has_upper and has_lower and has_digit and has_special
    
    def create_user(self, username: str, email: str, role: Role, 
                   permissions: Set[Permission], password: str) -> str:
        """Cria novo usuário"""
        # Verificar se username já existe
        if self._get_user_by_username(username):
            raise ValidationError("Username já existe")
        
        # Validar senha
        if not self._validate_password(password):
            raise ValidationError("Senha não atende aos critérios de segurança")
        
        # Criar usuário
        user_id = secrets.token_hex(8)
        user = User(
            id=user_id,
            username=username,
            email=email,
            role=role,
            permissions=permissions
        )
        
        self.users[user_id] = user
        self.user_passwords[user_id] = self.password_manager.hash_password(password)
        
        # Log de auditoria
        audit_logger.log_user_action(
            user_id="system",
            action="USER_CREATE",
            resource="USER",
            resource_id=user_id,
            details={"username": username, "role": role.value}
        )
        
        return user_id
    
    def get_user_permissions(self, user_id: str) -> Set[Permission]:
        """Retorna permissões do usuário"""
        user = self.users.get(user_id)
        if not user:
            return set()
        
        return user.permissions
    
    def cleanup_expired_sessions(self):
        """Remove sessões expiradas"""
        expired_sessions = [
            session_id for session_id, session in self.sessions.items()
            if session.is_expired()
        ]
        
        for session_id in expired_sessions:
            del self.sessions[session_id]


class InputValidator:
    """Validador de entrada com proteção contra ataques"""
    
    @staticmethod
    def validate_sql_injection(input_str: str) -> bool:
        """Valida contra SQL injection"""
        dangerous_patterns = [
            "';", "--", "/*", "*/", "xp_", "sp_",
            "union", "select", "insert", "update", "delete",
            "drop", "create", "alter", "exec", "execute"
        ]
        
        input_lower = input_str.lower()
        return not any(pattern in input_lower for pattern in dangerous_patterns)
    
    @staticmethod
    def validate_xss(input_str: str) -> bool:
        """Valida contra XSS"""
        dangerous_patterns = [
            "<script", "</script", "javascript:", "onload=",
            "onerror=", "onclick=", "onmouseover="
        ]
        
        input_lower = input_str.lower()
        return not any(pattern in input_lower for pattern in dangerous_patterns)
    
    @staticmethod
    def sanitize_input(input_str: str) -> str:
        """Sanitiza entrada do usuário"""
        import html
        
        # Escapar HTML
        sanitized = html.escape(input_str)
        
        # Remover caracteres de controle
        sanitized = ''.join(char for char in sanitized if ord(char) >= 32)
        
        return sanitized.strip()


# Instância global do gerenciador de segurança
security_manager = SecurityManager()
