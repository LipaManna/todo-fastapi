import React, { useEffect } from 'react'
import { useAppDispatch, useAppSelector } from '../store/hooks'
import { fetchTodos } from '../slices/ToDo'
import TodoList from '../components/todo/TodoList'
import TodoForm from '../components/todo/TodoForm'

const Dashboard = () => {
  const dispatch = useAppDispatch()
  const { todos, loading, error } = useAppSelector((state) => state.todo)

  // Fetch todos when component mounts
  useEffect(() => {
    dispatch(fetchTodos())
  }, [dispatch])

  if (loading) {
    return <div>Loading todos...</div>
  }

  if (error) {
    return <div>Error: {error}</div>
  }

  return (
    <div>
      <h1>Todo Dashboard</h1>
      <TodoForm />
      <TodoList todos={todos} />
    </div>
  )
}

export default Dashboard
