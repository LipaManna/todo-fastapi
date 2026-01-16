import { createBrowserRouter, RouterProvider } from "react-router-dom";
import Layout from "../components/layout/Layout";
import Home from "../pages/Home";
import Login from "../pages/Login";
import Signup from "../pages/Signup";
import Dashboard from "../pages/Dashboard";
import { ProtectedRoute, PublicRoute } from "../auth";
import AuthLayout from "../auth/AuthLayout";

// Create router configuration
const createRouter = () => {
  return createBrowserRouter([
    {
      path: "/",
      element: (
        <ProtectedRoute>
          <Layout />
        </ProtectedRoute>
      ),
      children: [
        {
          path: "/home",
          element: <Home />,
        },
        {
          path: "/dashboard",
          element: <Dashboard />,
        },
      ],
    },
    // {
    //   path: "/login",
    //   element: (
    //     <PublicRoute>
    //       <Login />
    //     </PublicRoute>
    //   ),
    // },
    // {
    //   path: "/signup",
    //   element: (
    //     <PublicRoute>
    //       <Signup />
    //     </PublicRoute>
    //   ),
    // },
    {
      path: "/auth",
      element: <PublicRoute><AuthLayout /></PublicRoute>,
      children: [
        {
          path: "login",
          element: <Login />
        },
        {
          path: "signup",
          element: <Signup />
        }
      ]
    }
  ]);
};

export default function Routes() {
  // Create router inside component so it has access to AuthProvider context
  const router = createRouter();
  return <RouterProvider router={router} />;
}
