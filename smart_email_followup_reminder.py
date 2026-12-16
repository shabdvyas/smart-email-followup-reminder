# Smart Email Follow-up Reminder - pure stdlib demo
import math
from dataclasses import dataclass
@dataclass
class SentEmail:
    recipient:str; subject:str; days_ago:float; importance:int
    recipient_responsiveness:float  # 0..1, how fast they usually reply
    followups_sent:int=0; replied:bool=False
    def reply_probability(self):
        base=0.35+0.6*self.recipient_responsiveness
        return round(base*math.exp(-0.22*self.days_ago),3)
    def urgency(self):
        if self.replied: return 0
        age_factor=min(self.days_ago/7,1.5)
        return round(self.importance*2+age_factor*3-self.followups_sent*1.5,2)
    def status(self):
        if self.replied: return "REPLIED"
        if self.days_ago<2: return "WAIT"
        if self.urgency()>=11: return "FOLLOW UP NOW"
        if self.days_ago>=4: return "FOLLOW UP"
        return "WAIT"
    def next_followup_in_days(self):
        ideal_gap=2 if self.importance>=4 else 4
        return max(0,ideal_gap-self.days_ago+self.followups_sent*ideal_gap)
    def draft(self):
        name=self.recipient.split()[0]
        if self.followups_sent==0:
            return (f"Hi {name}, just floating this to the top of your inbox - "
                    f"would love your thoughts on '{self.subject}'.")
        if self.followups_sent==1:
            return (f"Hi {name}, a gentle second nudge on '{self.subject}' - "
                    "happy to share more detail if helpful.")
        return (f"Hi {name}, last check-in from me on '{self.subject}' - "
                "should I close the loop on this?")
    def tone(self):
        return "firm" if self.importance>=5 else "warm" if self.importance>=3 else "light"
def analyse(emails):
    pending=[e for e in emails if not e.replied]
    ranked=sorted(pending,key=lambda e:e.urgency(),reverse=True)
    print("=== Smart Email Follow-up Reminders ===")
    for e in ranked:
        print(f"\n[{e.status()}] {e.recipient} - {e.subject}")
        print(f" Sent {e.days_ago:.0f} days ago | Importance {e.importance}/5 | "
              f"Follow-ups sent: {e.followups_sent} | Tone: {e.tone()}")
        print(f" Urgency score: {e.urgency()} | Reply chance without nudge: "
              f"{e.reply_probability()*100:.0f}%")
        wait=e.next_followup_in_days()
        print(" Action:", "send today" if wait==0 else f"wait {wait:.0f} more day(s)")
        if e.status().startswith("FOLLOW"):
            print(" Draft:",e.draft())
    due=[e for e in ranked if e.status().startswith("FOLLOW")]
    print(f"\nSummary: {len(pending)} awaiting reply, {len(due)} need a follow-up now, "
          f"{sum(1 for e in emails if e.replied)} already replied.")
    if due: print("Start with:",due[0].recipient,"-",due[0].subject)
    avg_wait=sum(e.days_ago for e in pending)/len(pending) if pending else 0
    print(f"Average waiting time: {avg_wait:.1f} days")
    return ranked
def demo_emails():
    return [SentEmail("Admissions Office","Grade 11 application question",6,5,0.5,0),
        SentEmail("Client Rohan","Website quotation for bakery site",3,4,0.8,0),
        SentEmail("School Teacher","Science project submission",1,3,0.9,0),
        SentEmail("Brand Partner","Collaboration proposal",9,4,0.3,1),
        SentEmail("Vendor Support","Domain renewal invoice",5,2,0.6,0),
        SentEmail("Old Lead","Intro call request",14,2,0.2,2),
        SentEmail("Friend Aman","Weekend plan",2,1,0.95,0,True)]
def main():
    emails=demo_emails(); ranked=analyse(emails); weekly_followup_plan(emails)
    assert ranked and ranked[0].urgency()>=ranked[-1].urgency()
def weekly_followup_plan(emails):
    print("\nSuggested follow-up plan for this week:")
    pending=sorted((e for e in emails if not e.replied),
                   key=lambda e:e.urgency(),reverse=True)
    days=["Monday","Tuesday","Wednesday","Thursday","Friday"]
    for index,email in enumerate(pending):
        day=days[min(index,len(days)-1)]
        print(f" - {day}: {email.recipient} ({email.status().lower()}, "
              f"urgency {email.urgency()})")
    print(" Rule: never send more than 3 follow-ups to one person;")
    print(" after that, close the loop politely and move on.")
if __name__=="__main__":
    main()
