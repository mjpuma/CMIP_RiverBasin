from cmip_catalog import query_facets

def test_cmip7_temperature():
    q=query_facets('CMIP7','tas','historical',member='r1i1p1f1')
    assert q['frequency']=='mon' and q['region']=='GLB'
    assert q['variable_branding_suffix']=='tavg-h2m-hxy-u'
    assert q['variant_label']=='r1i1p1f1'
    assert 'table_id' not in q

def test_cmip6_temperature():
    q=query_facets('CMIP6','tas','historical',member='r1i1p1f1')
    assert q['table_id']=='Amon' and q['member_id']=='r1i1p1f1'
