from datetime import datetime,timedelta,timezone
from uuid import uuid4
import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerificationError
class Auth:
    def __init__(self,settings):
        self.secret=settings.jwt_secret.get_secret_value(); self.hasher=PasswordHasher()
        self.users={name:(self.hasher.hash(getattr(settings,name+'_password').get_secret_value()),role) for name,role in [('admin','admin'),('operator','operator'),('reporter','reporter')]}
        self.dummy=self.hasher.hash('dummy-credential-not-valid')
    def login(self,name,password):
        entry=self.users.get(name)
        try: ok=self.hasher.verify(entry[0] if entry else self.dummy,password)
        except VerificationError: ok=False
        if not entry or not ok: return None
        return self.tokens(name,entry[1])
    def tokens(self,sub,role):
        now=datetime.now(timezone.utc)
        def issue(kind,ttl): return jwt.encode({'sub':sub,'role':role,'typ':kind,'iat':now,'exp':now+ttl,'jti':str(uuid4())},self.secret,algorithm='HS256')
        return {'access_token':issue('access',timedelta(minutes=15)),'refresh_token':issue('refresh',timedelta(days=1)),'token_type':'bearer'}
    def decode(self,token,kind):
        try:
            claims=jwt.decode(token,self.secret,algorithms=['HS256'],options={'require':['sub','role','typ','iat','exp','jti']})
            if claims['typ']!=kind or claims['sub'] not in self.users or self.users[claims['sub']][1]!=claims['role']: return None
            return claims
        except jwt.PyJWTError: return None
