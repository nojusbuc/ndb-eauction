import { useEffect, useState } from "react";
import { Button, Table } from "antd";
import { Link } from "react-router-dom";
import { api, currentUser } from "../api";

export default function MyAuctions() {
  const [auctions, setAuctions] = useState([]);

  function load() {
    api("/users/" + currentUser()._id + "/auctions").then(setAuctions);
  }

  useEffect(load, []);

  async function cancel(id) {
    await api("/auctions/" + id, "DELETE");
    load();
  }

  const columns = [
    { title: "Title", dataIndex: "title", render: (title, a) => <Link to={"/auctions/" + a._id}>{title}</Link> },
    { title: "Current price", dataIndex: "currentPrice" },
    { title: "Bids", dataIndex: "bidCount" },
    { title: "Status", dataIndex: "status" },
    {
      title: "",
      render: (a) => a.status === "active" && a.bidCount === 0 && <Button onClick={() => cancel(a._id)}>Cancel</Button>,
    },
  ];

  return (
    <>
      <h2>My auctions</h2>
      <Table rowKey="_id" dataSource={auctions} columns={columns} />
    </>
  );
}
