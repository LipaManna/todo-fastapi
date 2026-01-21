import React, { useState } from 'react'
import { Button, Badge } from 'react-bootstrap'

const TodoItem = ({ todo, index, onDelete, onToggleStatus, onEdit }) => {
  const [isEditing, setIsEditing] = useState(false)
  const [editData, setEditData] = useState({
    title: todo.title || todo.name, // Support both for backward compatibility
    description: todo.description,
  })

  const handleSave = () => {
    onEdit(todo.id, editData)
    setIsEditing(false)
  }

  const handleCancel = () => {
    setEditData({
      title: todo.title || todo.name,
      description: todo.description,
    })
    setIsEditing(false)
  }

  const getStatusVariant = (status) => {
    switch (status) {
      case 'Completed':
        return 'success'
      case 'In-progress':
        return 'warning'
      default:
        return 'secondary'
    }
  }

  return (
    <tr>
      <td>{index}</td>
      <td>
        {isEditing ? (
          <input
            type="text"
            value={editData.title}
            onChange={(e) => setEditData({ ...editData, title: e.target.value })}
            className="form-control"
          />
        ) : (
          todo.title || todo.name
        )}
      </td>
      <td>
        {isEditing ? (
          <input
            type="text"
            value={editData.description}
            onChange={(e) => setEditData({ ...editData, description: e.target.value })}
            className="form-control"
          />
        ) : (
          todo.description
        )}
      </td>
      <td>
        <Badge bg={getStatusVariant(todo.status)}>
          {todo.status}
        </Badge>
      </td>
      <td>
        {isEditing ? (
          <>
            <Button
              variant="success"
              size="sm"
              onClick={handleSave}
              className="me-2"
            >
              Save
            </Button>
            <Button variant="secondary" size="sm" onClick={handleCancel}>
              Cancel
            </Button>
          </>
        ) : (
          <>
            <Button
              variant="primary"
              size="sm"
              onClick={() => setIsEditing(true)}
              className="me-2"
            >
              Edit
            </Button>
            <Button
              variant="warning"
              size="sm"
              onClick={() => onToggleStatus(todo.id, todo.status)}
              className="me-2"
            >
              Toggle
            </Button>
            <Button
              variant="danger"
              size="sm"
              onClick={() => onDelete(todo.id)}
            >
              Delete
            </Button>
          </>
        )}
      </td>
    </tr>
  )
}

export default TodoItem
