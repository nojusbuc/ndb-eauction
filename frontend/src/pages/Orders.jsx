import { useEffect, useState } from "react";
import { Button, Table, Tag, message } from "antd";
import { api, currentUser } from "../api";

// Orders where I am the buyer or the seller.
// Buyer: Pay (pending) -> Complete (paid). Seller only sees the status.
export default function Orders() {
  const [orders, setOrders] = useState([]);
  const user = currentUser();
  const myId = user && (user._id || user.id);

  async function load() {
    setOrders(await api("/orders"));
  }

  useEffect(() => {
    load();
  }, []);

  async function act(orderId, action) {
    try {
      await api(`/orders/${orderId}/${action}`, "POST");
      load();
    } catch (e) {
      message.error(e.message);
    }
  }

  const columns = [
    { title: "Item", dataIndex: "title" },
    { title: "Price", dataIndex: "price" },
    { title: "My role", render: (_, o) => (o.buyerId === myId ? "Buyer" : "Seller") },
    { title: "Status", dataIndex: "status", render: (s) => <Tag>{s}</Tag> },
    {
      title: "Action",
      render: (_, o) => {
        if (o.buyerId !== myId) return null;
        if (o.status === "pending") return <Button type="primary" onClick={() => act(o._id, "pay")}>Pay</Button>;
        if (o.status === "paid") return <Button type="primary" onClick={() => act(o._id, "complete")}>Complete</Button>;
        return null;
      },
    },
  ];

  return <Table rowKey="_id" dataSource={orders} columns={columns} pagination={false} />;
}
