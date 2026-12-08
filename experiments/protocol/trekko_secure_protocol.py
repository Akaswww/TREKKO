"""Experimental end-to-end group-key packet codec; not a radio transport."""
import os, struct, time, unittest
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.exceptions import InvalidTag
# version, kind, expedition UUID bytes, packet UUID bytes, sender, recipient, expiry
HEADER = struct.Struct('!BB16s16sHHQ')
MESSAGE, SOS, ACK = 1, 2, 3

def seal(key, expedition, sender, recipient, kind, payload, ttl=300, now=None):
    now = int(time.time()) if now is None else now
    if len(key)!=32 or len(expedition)!=16 or kind not in (1,2,3): raise ValueError('Invalid metadata')
    if not 1<=sender<=65534 or not 1<=recipient<=65535 or not 1<=ttl<=3600 or len(payload)>160: raise ValueError('Invalid packet')
    if kind==ACK and (len(payload)!=16 or recipient==65535): raise ValueError('Invalid ACK')
    header=HEADER.pack(1,kind,expedition,os.urandom(16),sender,recipient,now+ttl)
    nonce=os.urandom(12)
    return header+nonce+AESGCM(key).encrypt(nonce,payload,header)

class Receiver:
    def __init__(self,key,expedition,recipient):
        self.key,self.expedition,self.recipient=key,expedition,recipient
        self.seen={}
    def open(self,packet,now=None):
        now=int(time.time()) if now is None else now
        n=HEADER.size
        if not n+28<=len(packet)<=n+28+160: raise ValueError('Invalid size')
        version,kind,exp,pid,sender,recipient,expiry=HEADER.unpack(packet[:n])
        payload=AESGCM(self.key).decrypt(packet[n:n+12],packet[n+12:],packet[:n])
        if version!=1 or kind not in (1,2,3) or exp!=self.expedition or recipient not in (self.recipient,65535) or not 1<=sender<=65534: raise ValueError('Invalid metadata')
        if expiry<=now or expiry>now+3600: raise ValueError('Expired or invalid clock')
        if kind==ACK and (len(payload)!=16 or recipient==65535): raise ValueError('Invalid ACK')
        self.seen={k:v for k,v in self.seen.items() if v>now}
        if pid in self.seen: raise ValueError('Duplicate packet')
        if len(self.seen)>=10000: raise ValueError('Replay cache full')
        self.seen[pid]=expiry
        return dict(kind=kind,id=pid,sender=sender,recipient=recipient,payload=payload)

class Tests(unittest.TestCase):
    def setUp(self):
        self.key=os.urandom(32); self.exp=os.urandom(16); self.r=Receiver(self.key,self.exp,2)
        self.p=seal(self.key,self.exp,1,2,MESSAGE,b'hello',now=100)
    def test_roundtrip(self): self.assertEqual(self.r.open(self.p,100)['payload'],b'hello')
    def test_tamper(self):
        for i in (2,HEADER.size,len(self.p)-1):
            p=bytearray(self.p); p[i]^=1
            with self.assertRaises(InvalidTag): self.r.open(bytes(p),100)
    def test_wrong_key(self):
        with self.assertRaises(InvalidTag): Receiver(os.urandom(32),self.exp,2).open(self.p,100)
    def test_expiry(self):
        with self.assertRaises(ValueError): self.r.open(self.p,400)
    def test_replay(self):
        self.r.open(self.p,100)
        with self.assertRaises(ValueError): self.r.open(self.p,101)
    def test_group(self):
        with self.assertRaises(ValueError): Receiver(self.key,os.urandom(16),2).open(self.p,100)
    def test_recipient(self):
        with self.assertRaises(ValueError): Receiver(self.key,self.exp,3).open(self.p,100)
    def test_ack(self):
        msg=self.r.open(self.p,100)
        ack=seal(self.key,self.exp,2,1,ACK,msg['id'],now=100)
        self.assertEqual(Receiver(self.key,self.exp,1).open(ack,100)['payload'],msg['id'])
if __name__=='__main__': unittest.main(verbosity=2)
