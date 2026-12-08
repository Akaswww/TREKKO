from mobile_rag import Retriever
r=Retriever()
cases=[('How do I pitch a tent?','tent'),('How can I make drinking water safe?','water'),('How do I use a compass?','compass'),('What should I do if I lose the trail?','lost'),('How do I pack my backpack?','pack'),('How do I avoid lightning?','lightning')]
passed=0
for q,expected in cases:
    hits=r.search(q)
    ok=any(h['id']==expected for h in hits); passed+=ok
    print(q, 'PASS' if ok else 'REVIEW', [(h['id'],round(h['score'],3)) for h in hits])
print(f'Recall@3: {passed}/{len(cases)}')
print('Unrelated query:',[(h['id'],h['score']) for h in r.search('How do I compile a Java program?')])
