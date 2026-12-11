import { Button, ConfigProvider, Layout, Menu, Tag } from "antd";
import { Link, Navigate, Route, Routes, useLocation, useNavigate } from "react-router-dom";
import { api, currentUser } from "./api";
import Login from "./pages/Login";
import Auctions from "./pages/Auctions";
import Auction from "./pages/Auction";
import CreateAuction from "./pages/CreateAuction";
import MyAuctions from "./pages/MyAuctions";
import Orders from "./pages/Orders";
import User from "./pages/User";
import Reports from "./pages/Reports";

// Pages that only make sense for a logged-in user
function loginRequired(page) {
  return currentUser() ? page : <Navigate to="/login" />;
}

export default function App() {
  const user = currentUser();
  const navigate = useNavigate();
  const location = useLocation(); // to highlight the current page in the menu

  async function logout() {
    await api("/logout", "POST");
    localStorage.clear();
    navigate("/login");
  }

  const menu = [{ key: "/", label: <Link to="/">Auctions</Link> }];
  if (user) {
    menu.push(
      { key: "/create", label: <Link to="/create">Create auction</Link> },
      { key: "/my-auctions", label: <Link to="/my-auctions">My auctions</Link> },
      { key: "/orders", label: <Link to="/orders">My orders</Link> },
      { key: "/reports", label: <Link to="/reports">Reports</Link> },
    );
  }

  return (
    <ConfigProvider theme={{ token: { colorPrimary: "#6d28d9" } }}>
      <Layout style={{ minHeight: "100vh" }}>
        <Layout.Header style={{ display: "flex", alignItems: "center", gap: 16 }}>
          <b style={{ color: "white", fontSize: 18 }}>E-Auction</b>
          <Menu theme="dark" mode="horizontal" selectedKeys={[location.pathname]} items={menu} style={{ flex: 1, minWidth: 0 }} />
          {/* Who is logged in, big enough to tell two demo windows apart */}
          {user ? (
            <>
              <Tag color="gold" style={{ fontSize: 14, padding: "4px 10px" }}>{user.name} {user.surname}</Tag>
              <Button onClick={logout}>Logout</Button>
            </>
          ) : (
            <Link to="/login"><Button type="primary">Login</Button></Link>
          )}
        </Layout.Header>

        <Layout.Content style={{ padding: 24 }}>
          <div style={{ background: "white", padding: 24, borderRadius: 8 }}>
            <Routes>
              <Route path="/" element={<Auctions />} />
              <Route path="/login" element={<Login />} />
              <Route path="/auctions/:id" element={<Auction />} />
              <Route path="/create" element={loginRequired(<CreateAuction />)} />
              <Route path="/my-auctions" element={loginRequired(<MyAuctions />)} />
              <Route path="/orders" element={loginRequired(<Orders />)} />
              <Route path="/users/:id" element={<User />} />
              <Route path="/reports" element={<Reports />} />
            </Routes>
          </div>
        </Layout.Content>
      </Layout>
    </ConfigProvider>
  );
}
