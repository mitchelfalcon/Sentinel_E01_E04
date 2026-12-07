"""Virtual device state machine; no ESP32/SX1262 instructions or electrical simulation."""
from dataclasses import dataclass, field
from enum import Enum

class State(str,Enum):
    SLEEP='SLEEP'; DETECT='DETECT'; TX='TX'; WAIT_ACK='WAIT_ACK'; RETRY='RETRY'; SUCCESS='SUCCESS'; FAILED='FAILED'

@dataclass
class VirtualDevice:
    max_attempts:int=3
    state:State=State.SLEEP
    attempts:int=0
    trace:list=field(default_factory=list)
    def move(self,state,reason):
        self.state=state; self.trace.append({'step':len(self.trace)+1,'state':state.value,'attempt':self.attempts,'reason':reason})
    def alert(self, outcomes, battery_ok=True, radio_ok=True):
        if type(self.max_attempts) is not int or not 1<=self.max_attempts<=10: raise ValueError('max_attempts')
        if self.state!=State.SLEEP: raise ValueError('Single alert per virtual device')
        self.move(State.DETECT,'synthetic trigger')
        if not battery_ok or not radio_ok:
            self.move(State.FAILED,'battery guard' if not battery_ok else 'radio unavailable'); return self.trace
        for outcome in list(outcomes)[:self.max_attempts]:
            self.attempts+=1; self.move(State.TX,'virtual frame'); self.move(State.WAIT_ACK,'virtual receiver')
            if outcome=='ack':
                self.move(State.SUCCESS,'valid virtual ACK'); return self.trace
            if outcome not in ('timeout','bad_ack'): raise ValueError('unknown outcome')
            if self.attempts<self.max_attempts: self.move(State.RETRY,outcome)
        self.move(State.FAILED,'attempts exhausted or input ended'); return self.trace

def run():
    specs=[('nominal',['ack'],True,True,'SUCCESS'),('retry',['timeout','ack'],True,True,'SUCCESS'),
           ('ack_invalid',['bad_ack','ack'],True,True,'SUCCESS'),('link_loss',['timeout']*3,True,True,'FAILED'),
           ('low_battery',['ack'],False,True,'FAILED'),('radio_fault',['ack'],True,False,'FAILED')]
    rows=[]; traces={}
    for name,seq,battery,radio,expected in specs:
        dev=VirtualDevice(); traces[name]=dev.alert(seq,battery,radio)
        rows.append({'scenario':name,'expected':expected,'actual':dev.state.value,'attempts':dev.attempts,'pass':dev.state.value==expected})
    return rows,traces
