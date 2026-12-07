import { useEffect, useState } from "react";
import { Select, Table } from "antd";
import { Link } from "react-router-dom";
import { api } from "../api";

export default function Auctions() {
  const [auctions, setAuctions] = useState([]);
  const [categories, setCategories] = useState([]);
  const [categoryId, setCategoryId] = useState(null);

  useEffect(() => {
    api("/categories").then(setCategories);
  }, []);

  useEffect(() => {
    api("/auctions" + (categoryId ? "?categoryId=" + categoryId : "")).then(setAuctions);
  }, [categoryId]);

  const columns = [
    { title: "Title", dataIndex: "title", render: (title, a) => <Link to={"/auctions/" + a._id}>{title}</Link> },
    { title: "Current price", dataIndex: "currentPrice" },
    { title: "Bids", dataIndex: "bidCount" },
    { title: "Ends", dataIndex: "endAt", render: (endAt) => new Date(endAt).toLocaleString() },
  ];

  return (
    <>
      <h2>Active auctions</h2>
      <Select
        placeholder="All categories"
        allowClear
        style={{ width: 200 }}
        onChange={setCategoryId}
        options={categories.map((c) => ({ value: c._id, label: c.name }))}
      />
      <Table rowKey="_id" dataSource={auctions} columns={columns} />
    </>
  );
}
