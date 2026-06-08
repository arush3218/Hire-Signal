import random
import uuid
import datetime
from backend.database import SessionLocal, Base, engine
from backend.models import JobPosting, SkillMention
from backend.aggregator import recompute_aggregates

def get_week_start(dt):
    return (dt - datetime.timedelta(days=dt.weekday())).date()

def seed():
    session = SessionLocal()
    roles = ['Software Engineer', 'Data Analyst', 'Product Manager', 'Data Scientist', 'DevOps Engineer']
    skills_map = {
        'Software Engineer': ['Python', 'JavaScript', 'React', 'Go', 'Docker', 'AWS'],
        'Data Analyst': ['SQL', 'Python', 'Tableau', 'Excel', 'Pandas'],
        'Product Manager': ['Jira', 'Agile', 'SQL', 'Data Analysis', 'Figma'],
        'Data Scientist': ['Python', 'Machine Learning', 'SQL', 'TensorFlow', 'PyTorch'],
        'DevOps Engineer': ['Docker', 'Kubernetes', 'AWS', 'Terraform', 'CI/CD', 'Linux']
    }
    
    if session.query(JobPosting).count() > 0:
        print("Database already has data. Assuming mock data is present.")
        session.close()
        return

    print("Seeding SQLite database with mock data for charts...")
    now = datetime.datetime.utcnow()
    
    for i in range(800):
        role = random.choice(roles)
        days_ago = random.randint(0, 56)
        scraped_at = now - datetime.timedelta(days=days_ago)
        week_start = get_week_start(scraped_at)
        
        job = JobPosting(
            id=uuid.uuid4(),
            title=f"Senior {role}" if random.random() > 0.5 else role,
            company=f"TechCorp {random.randint(1, 100)}",
            location="Remote" if random.random() > 0.3 else "New York, NY",
            seniority="Senior" if random.random() > 0.5 else "Mid",
            remote_type="remote" if random.random() > 0.3 else "onsite",
            description=f"Looking for a great {role}.",
            source="MockScraper",
            role_category=role,
            scraped_at=scraped_at,
            week_start=week_start
        )
        session.add(job)
        
        job_skills = random.sample(skills_map[role], k=random.randint(3, min(5, len(skills_map[role]))))
        for s in job_skills:
            sm = SkillMention(
                id=uuid.uuid4(),
                job_id=job.id,
                skill=s,
                week_start=week_start
            )
            session.add(sm)
            
    session.commit()
    print("Computing aggregates...")
    recompute_aggregates(session)
    print("Database seeded and aggregated.")
    session.close()

if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)
    seed()
