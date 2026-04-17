from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from auth import get_current_user
from database import get_db
from models import Todo, User
from schemas import TodoCreate, TodoOut, TodoUpdate

router = APIRouter()


@router.get("", response_model=list[TodoOut])
def list_todos(
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
    skip: int = Query(0, ge=0, description="分页偏移"),
    limit: int = Query(50, ge=1, le=100, description="每页条数上限 100"),
):
    q = (
        db.query(Todo)
        .filter(Todo.owner_id == current.id)
        .order_by(Todo.id)
        .offset(skip)
        .limit(limit)
    )
    return q.all()


@router.post("", response_model=TodoOut, status_code=status.HTTP_201_CREATED)
def create_todo(
    body: TodoCreate,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    todo = Todo(title=body.title.strip(), description=body.description, owner_id=current.id)
    db.add(todo)
    db.commit()
    db.refresh(todo)
    return todo


@router.get("/{todo_id}", response_model=TodoOut)
def get_todo(
    todo_id: int,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    todo = db.query(Todo).filter(Todo.id == todo_id, Todo.owner_id == current.id).first()
    if not todo:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")
    return todo


@router.patch("/{todo_id}", response_model=TodoOut)
def update_todo(
    todo_id: int,
    body: TodoUpdate,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    todo = db.query(Todo).filter(Todo.id == todo_id, Todo.owner_id == current.id).first()
    if not todo:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")
    data = body.model_dump(exclude_unset=True)
    if "title" in data and data["title"] is not None:
        todo.title = data["title"].strip()
    if "description" in data:
        todo.description = data["description"]
    db.commit()
    db.refresh(todo)
    return todo


@router.delete("/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_todo(
    todo_id: int,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    todo = db.query(Todo).filter(Todo.id == todo_id, Todo.owner_id == current.id).first()
    if not todo:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")
    db.delete(todo)
    db.commit()
    return None
