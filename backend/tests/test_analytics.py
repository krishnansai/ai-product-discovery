def test_optin_and_small_cohort_suppression(setup):
 c,h,f=setup
 assert c.get('/api/analytics/demand',headers=h['developer']).json()==[]
 assert c.post('/api/analytics/events',headers=h['buyer'],json={'kind':'click','product_id':1}).status_code==403
 assert c.put('/api/privacy/consent',headers=h['buyer'],json={'analytics_consent':True}).status_code==200
 assert c.get('/api/analytics/demand',headers=h['developer']).json()==[]
