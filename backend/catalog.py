COURSE_CATALOG = [
    {"id":"py01","title":"Python for Everybody","provider":"Coursera","url":"https://coursera.org/specializations/python","skills":["Python","programming","data structures"],"weeks":4},
    {"id":"py02","title":"Automate the Boring Stuff with Python","provider":"Free","url":"https://automatetheboringstuff.com","skills":["Python","automation","scripting"],"weeks":3},
    {"id":"js01","title":"JavaScript Algorithms and Data Structures","provider":"freeCodeCamp","url":"https://freecodecamp.org/learn/javascript-algorithms-and-data-structures","skills":["JavaScript","algorithms"],"weeks":5},
    {"id":"re01","title":"React - The Complete Guide","provider":"Udemy","url":"https://udemy.com/course/react-the-complete-guide-incl-redux","skills":["React","frontend","JavaScript"],"weeks":6},
    {"id":"dk01","title":"Docker Mastery","provider":"Udemy","url":"https://udemy.com/course/docker-mastery","skills":["Docker","containers","DevOps"],"weeks":3},
    {"id":"k801","title":"Kubernetes Basics","provider":"Official Docs","url":"https://kubernetes.io/docs/tutorials/kubernetes-basics","skills":["Kubernetes","orchestration","containers"],"weeks":4},
    {"id":"sq01","title":"SQL for Data Analysis","provider":"Udacity","url":"https://udacity.com/course/sql-for-data-analysis--ud198","skills":["SQL","databases","queries"],"weeks":3},
    {"id":"pg01","title":"PostgreSQL Tutorial","provider":"Free","url":"https://postgresqltutorial.com","skills":["PostgreSQL","databases","SQL"],"weeks":2},
    {"id":"aw01","title":"AWS Cloud Practitioner Essentials","provider":"AWS Free","url":"https://aws.amazon.com/training/digital/aws-cloud-practitioner-essentials","skills":["AWS","cloud","EC2","S3"],"weeks":3},
    {"id":"aw02","title":"AWS Solutions Architect Associate","provider":"A Cloud Guru","url":"https://acloudguru.com/course/aws-certified-solutions-architect-associate","skills":["AWS","Lambda","RDS","cloud architecture"],"weeks":8},
    {"id":"gi01","title":"Git and GitHub Crash Course","provider":"freeCodeCamp","url":"https://youtube.com/watch?v=RGOj5yH7evk","skills":["Git","GitHub","version control"],"weeks":1},
    {"id":"ci01","title":"GitHub Actions CI/CD","provider":"GitHub Docs","url":"https://docs.github.com/en/actions","skills":["CI/CD","GitHub Actions","DevOps"],"weeks":2},
    {"id":"fa01","title":"FastAPI Tutorial","provider":"Official Docs","url":"https://fastapi.tiangolo.com/tutorial","skills":["FastAPI","Python","REST API","backend"],"weeks":2},
    {"id":"ml01","title":"Machine Learning by Andrew Ng","provider":"Coursera","url":"https://coursera.org/learn/machine-learning","skills":["Machine Learning","Python","algorithms"],"weeks":11},
    {"id":"dl01","title":"Deep Learning Specialization","provider":"Coursera","url":"https://coursera.org/specializations/deep-learning","skills":["Deep Learning","Neural Networks","TensorFlow"],"weeks":16},
    {"id":"rd01","title":"Redis Crash Course","provider":"freeCodeCamp","url":"https://youtube.com/watch?v=XCsS_NVAa1g","skills":["Redis","caching","databases"],"weeks":1},
    {"id":"sy01","title":"System Design Primer","provider":"GitHub","url":"https://github.com/donnemartin/system-design-primer","skills":["System Design","architecture","scalability"],"weeks":4},
    {"id":"li01","title":"Linux Command Line Basics","provider":"Udacity","url":"https://udacity.com/course/linux-command-line-basics--ud595","skills":["Linux","bash","command line"],"weeks":2},
    {"id":"ts01","title":"TypeScript Handbook","provider":"Official Docs","url":"https://typescriptlang.org/docs/handbook","skills":["TypeScript","JavaScript","frontend"],"weeks":2},
    {"id":"no01","title":"Node.js Crash Course","provider":"Traversy Media","url":"https://youtube.com/watch?v=fBNz5xF-Kx4","skills":["Node.js","JavaScript","backend","REST API"],"weeks":2},
    {"id":"dj01","title":"Django for Beginners","provider":"Official Docs","url":"https://docs.djangoproject.com/en/stable/intro/tutorial01","skills":["Django","Python","backend","web framework"],"weeks":4},
    {"id":"mo01","title":"MongoDB University","provider":"MongoDB Free","url":"https://university.mongodb.com","skills":["MongoDB","NoSQL","databases"],"weeks":3},
    {"id":"tf01","title":"TensorFlow Developer Certificate","provider":"Coursera","url":"https://coursera.org/professional-certificates/tensorflow-in-practice","skills":["TensorFlow","Deep Learning","ML"],"weeks":8},
    {"id":"gcp1","title":"Google Cloud Fundamentals","provider":"Google Free","url":"https://cloud.google.com/training/free-labs","skills":["GCP","cloud","Google Cloud"],"weeks":3},
    {"id":"sec1","title":"Cybersecurity Fundamentals","provider":"IBM Free","url":"https://coursera.org/learn/cybersecurity-roles-processes","skills":["Security","cybersecurity","networking"],"weeks":4},
]

def get_catalog_for_prompt():
    lines = []
    for c in COURSE_CATALOG:
        lines.append(f"[{c['id']}] {c['title']} ({c['provider']}) | skills: {', '.join(c['skills'])} | {c['weeks']} weeks | {c['url']}")
    return "\n".join(lines)
