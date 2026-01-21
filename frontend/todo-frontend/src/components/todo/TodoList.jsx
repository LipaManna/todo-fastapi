import React from 'react'
import { Table } from 'react-bootstrap'
import { useAppDispatch } from '../../store/hooks'
import { removeTodo, toggleTodoStatus, editTodo } from '../../slices/ToDo'
import TodoItem from './TodoItem'

const TodoList = ({ todos = [] }) => {
  const dispatch = useAppDispatch()

  const handleDelete = async (id) => {
    if (window.confirm('Are you sure you want to delete this todo?')) {
       dispatch(removeTodo(id))
    }
  }

  const handleToggleStatus = async (id, currentStatus) => {
    // Cycle through all statuses: Pending → In Progress → Completed → Pending
    let newStatus
    switch (currentStatus) {
      case 'Pending':
        newStatus = 'In-progress'
        break
      case 'In-progress':
        newStatus = 'Completed'
        break
      case 'Completed':
        newStatus = 'Pending'
        break
      default:
        newStatus = 'Pending'
    }
    dispatch(toggleTodoStatus({ id, status: newStatus }))
  }

  const handleEdit = async (id, updatedData) => {
     dispatch(editTodo({ id, ...updatedData }))
  }

  if (todos.length === 0) {
    return <div>No todos found. Create your first todo!</div>
  }

  return (
    <Table striped bordered hover>
      <thead>
        <tr>
          <th>Serial No.</th>
          <th>Title</th>
          <th>Description</th>
          <th>Status</th>
          <th>Action</th>
        </tr>
      </thead>
      <tbody>
        {todos.map((todo, index) => (
          <TodoItem
            key={todo.id}
            todo={todo}
            index={index + 1}
            onDelete={handleDelete}
            onToggleStatus={handleToggleStatus}
            onEdit={handleEdit}
          />
        ))}
      </tbody>
    </Table>
  )
}

export default TodoList
