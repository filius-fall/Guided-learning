from datetime import datetime, date
from enum import Enum
from typing import Optional, List

from sqlmodel import Field, SQLModel, Relationship, create_engine, Session
from fastapi import FastAPI, Depends, HTTPException


# Enums
class ProjectStatus(str, Enum):
    ACTIVE = "ACTIVE"
    BACKLOG = "BACKLOG"
    COMPLETED = "COMPLETED"


class TaskStatus(str, Enum):
    TODO = "TODO"
    IN_PROGRESS = "IN_PROGRESS"
    DONE = "DONE"
    BLOCKED = "BLOCKED"


class Priority(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


# Models
class Project(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    description: Optional[str] = None
    status: ProjectStatus = ProjectStatus.BACKLOG

    tasks: List["Task"] = Relationship(back_populates="project")


class Task(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    project_id: Optional[int] = Field(default=None, foreign_key="project.id")
    status: TaskStatus = TaskStatus.TODO
    priority: Optional[Priority] = None
    due_date: Optional[date] = None
    estimated_duration_minutes: Optional[int] = None
    parent_task_id: Optional[int] = Field(default=None, foreign_key="task.id")

    project: Optional[Project] = Relationship(back_populates="tasks")
    parent_task: Optional["Task"] = Relationship(
        back_populates="sub_tasks", sa_relationship_kwargs={"remote_side": "Task.id"}
    )
    sub_tasks: List["Task"] = Relationship(back_populates="parent_task")
    log_entries: List["LogEntry"] = Relationship(back_populates="task")


class LogEntry(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    content: str
    timestamp: datetime = Field(default_factory=datetime.now)
    duration_minutes: Optional[int] = None
    task_id: Optional[int] = Field(default=None, foreign_key="task.id")

    task: Optional[Task] = Relationship(back_populates="log_entries")


# Database setup
engine = create_engine("sqlite:///database.db")


def create_db_and_tables():
    SQLModel.metadata.create_all(engine)


def get_session():
    with Session(engine) as session:
        yield session


# FastAPI app
app = FastAPI()


@app.on_event("startup")
def on_startup():
    create_db_and_tables()


# Project Endpoints
@app.post("/projects/", response_model=Project)
def create_project(project: Project, session: Session = Depends(get_session)):
    session.add(project)
    session.commit()
    session.refresh(project)
    return project


@app.get("/projects/", response_model=List[Project])
def get_projects(session: Session = Depends(get_session)):
    return session.query(Project).all()


@app.get("/projects/{project_id}", response_model=Project)
def get_project(project_id: int, session: Session = Depends(get_session)):
    project = session.get(Project, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project


@app.put("/projects/{project_id}", response_model=Project)
def update_project(
    project_id: int, project: Project, session: Session = Depends(get_session)
):
    db_project = session.get(Project, project_id)
    if not db_project:
        raise HTTPException(status_code=404, detail="Project not found")
    project_data = project.model_dump(exclude_unset=True)
    for key, value in project_data.items():
        setattr(db_project, key, value)
    session.add(db_project)
    session.commit()
    session.refresh(db_project)
    return db_project


@app.delete("/projects/{project_id}")
def delete_project(project_id: int, session: Session = Depends(get_session)):
    project = session.get(Project, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    session.delete(project)
    session.commit()
    return {"message": "Project deleted successfully"}


# Task Endpoints
@app.post("/tasks/", response_model=Task)
def create_task(task: Task, session: Session = Depends(get_session)):
    session.add(task)
    session.commit()
    session.refresh(task)
    return task


@app.get("/tasks/", response_model=List[Task])
def get_tasks(session: Session = Depends(get_session)):
    return session.query(Task).all()


@app.get("/tasks/{task_id}", response_model=Task)
def get_task(task_id: int, session: Session = Depends(get_session)):
    task = session.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@app.put("/tasks/{task_id}", response_model=Task)
def update_task(task_id: int, task: Task, session: Session = Depends(get_session)):
    db_task = session.get(Task, task_id)
    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")
    task_data = task.model_dump(exclude_unset=True)
    for key, value in task_data.items():
        setattr(db_task, key, value)
    session.add(db_task)
    session.commit()
    session.refresh(db_task)
    return db_task


@app.delete("/tasks/{task_id}")
def delete_task(task_id: int, session: Session = Depends(get_session)):
    task = session.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    session.delete(task)
    session.commit()
    return {"message": "Task deleted successfully"}


# LogEntry Endpoints
@app.post("/log_entries/", response_model=LogEntry)
def create_log_entry(log_entry: LogEntry, session: Session = Depends(get_session)):
    session.add(log_entry)
    session.commit()
    session.refresh(log_entry)
    return log_entry


@app.get("/log_entries/", response_model=List[LogEntry])
def get_log_entries(session: Session = Depends(get_session)):
    return session.query(LogEntry).all()


@app.get("/log_entries/{log_entry_id}", response_model=LogEntry)
def get_log_entry(log_entry_id: int, session: Session = Depends(get_session)):
    log_entry = session.get(LogEntry, log_entry_id)
    if not log_entry:
        raise HTTPException(status_code=404, detail="LogEntry not found")
    return log_entry


@app.put("/log_entries/{log_entry_id}", response_model=LogEntry)
def update_log_entry(
    log_entry_id: int, log_entry: LogEntry, session: Session = Depends(get_session)
):
    db_log_entry = session.get(LogEntry, log_entry_id)
    if not db_log_entry:
        raise HTTPException(status_code=404, detail="LogEntry not found")
    log_entry_data = log_entry.model_dump(exclude_unset=True)
    for key, value in log_entry_data.items():
        setattr(db_log_entry, key, value)
    session.add(db_log_entry)
    session.commit()
    session.refresh(db_log_entry)
    return db_log_entry


@app.delete("/log_entries/{log_entry_id}")
def delete_log_entry(log_entry_id: int, session: Session = Depends(get_session)):
    log_entry = session.get(LogEntry, log_entry_id)
    if not log_entry:
        raise HTTPException(status_code=404, detail="LogEntry not found")
    session.delete(log_entry)
    session.commit()
    return {"message": "LogEntry deleted successfully"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8001)
