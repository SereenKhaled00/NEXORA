"""Synthetic Top-5 fixture using genuine ESCO concepts; not research results."""
from salma_services.skill_gap import analyze_top5
from salma_services.normalization import normalize_skills

def mock_gap():
    prefix = 'http://data.europa.eu/esco/skill/'
    communication, statistics, recruit, payroll, hr = [prefix+x for x in (
        '15d76317-c71a-4fa2-aadc-2ecc34e627b7','7ee4c2ea-b349-4bd2-81a3-ec31475d4833',
        '65715f7a-c791-416b-b88a-2933a1c81647','9d916d7c-89b3-4084-a6d9-e2b0b3091404',
        'e437eba1-3e22-41f2-8703-741e94785cba')]
    candidate = normalize_skills(['communication','data analysis'])['accepted_esco_skill_uris']
    titles = ['HR Administrator','HR Generalist','Recruitment Coordinator','Operations Assistant','Payroll Assistant']
    rows = [{'resume_id':'mock-candidate','job_id':f'mock-{i}','rank':i,'job_title':title} for i,title in enumerate(titles,1)]
    jobs = {f'mock-{i}':{'status':'accepted' if uris else 'unknown','uris':uris} for i,uris in enumerate([
        [communication,statistics,recruit,hr], [communication,hr,payroll], [recruit,hr], [], [payroll,prefix+'ecc18804-a466-40d9-98b4-fba5cd67dd4b']],1)}
    return analyze_top5('mock-candidate',candidate,rows,jobs,[hr])
