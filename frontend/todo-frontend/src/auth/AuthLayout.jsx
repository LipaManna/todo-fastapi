import React from 'react'
import Header from '../components/layout/Header'
import Footer from '../components/layout/Footer'
import { Outlet } from 'react-router-dom'

const AuthLayout = () => {
  return (
    <>
        <Outlet/>
      <Footer/>
    </>
  )
}

export default AuthLayout
