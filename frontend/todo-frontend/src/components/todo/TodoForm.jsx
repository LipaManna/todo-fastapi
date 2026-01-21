import React, { useState } from 'react'
import { Form, Button } from 'react-bootstrap'
import { useAppDispatch } from '../../store/hooks'
import { addTodo } from '../../slices/ToDo'

const TodoForm = () => {
  const dispatch = useAppDispatch()
  const [title, setTitle] = useState('')
  const [description, setDescription] = useState('')
  const [status, setStatus] = useState('Pending')
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e) => {
    e.preventDefault()
    
    if (!title.trim()) {
      alert('Please enter a todo title')
      return
    }

    setLoading(true)
    
    try {
      const result = await dispatch(addTodo({
        title: title.trim(),
        description: description.trim(),
        status,
      }))

      if (addTodo.fulfilled.match(result)) {
        // Reset form on success
        setTitle('')
        setDescription('')
        setStatus('Pending')
      } else {
        alert(`Error: ${result.payload}`)
      }
    } catch (error) {
      alert(`Error: ${error.message}`)
    } finally {
      setLoading(false)
    }
  }

  return (
    <Form onSubmit={handleSubmit} className="mb-4">
      <Form.Group className="mb-3">
        <Form.Label>Todo Title</Form.Label>
        <Form.Control
          type="text"
          placeholder="Enter todo title"
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          required
        />
      </Form.Group>

      <Form.Group className="mb-3">
        <Form.Label>Description</Form.Label>
        <Form.Control
          as="textarea"
          rows={3}
          placeholder="Enter description"
          value={description}
          onChange={(e) => setDescription(e.target.value)}
        />
      </Form.Group>

      <Form.Group className="mb-3">
        <Form.Label>Status</Form.Label>
        <Form.Select
          value={status}
          onChange={(e) => setStatus(e.target.value)}
        >
          <option value="Pending">Pending</option>
          <option value="In-progress">In Progress</option>
          <option value="Completed">Completed</option>
        </Form.Select>
      </Form.Group>

      <Button variant="primary" type="submit" disabled={loading}>
        {loading ? 'Adding...' : 'Add Todo'}
      </Button>
    </Form>
  )
}

export default TodoForm
