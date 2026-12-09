import { useEffect, useState } from "react";
import { Button, Input, Modal, Rate, Table, Tag, message } from "antd";
import { Link } from "react-router-dom";
import { api, currentUser } from "../api";

// Orders where I am the buyer or the seller.
// Buyer: Pay (pending) -> Complete (paid). After completed, both sides can leave a review.
export default function Orders() {
  const [orders, setOrders] = useState([]);
  const [reviewOrder, setReviewOrder] = useState(null); // the order being reviewed (opens the modal)
  const [rating, setRating] = useState(5);
  const [comment, setComment] = useState("");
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

  async function sendReview() {
    try {
      await api(`/orders/${reviewOrder._id}/review`, "POST", { rating, comment });
      message.success("Review saved");
      setReviewOrder(null);
      setComment("");
      setRating(5);
    } catch (e) {
      message.error(e.message); // e.g. "You already reviewed this order"
    }
  }

  const columns = [
    { title: "Item", dataIndex: "title" },
    { title: "Price", dataIndex: "price" },
    { title: "My role", render: (_, o) => (o.buyerId === myId ? "Buyer" : "Seller") },
    {
      title: "Other side",
      render: (_, o) => {
        const otherId = o.buyerId === myId ? o.sellerId : o.buyerId;
        return <Link to={"/users/" + otherId}>Profile</Link>;
      },
    },
    { title: "Status", dataIndex: "status", render: (s) => <Tag>{s}</Tag> },
    {
      title: "Action",
      render: (_, o) => {
        if (o.status === "completed") return <Button onClick={() => setReviewOrder(o)}>Review</Button>;
        if (o.buyerId !== myId) return null;
        if (o.status === "pending") return <Button type="primary" onClick={() => act(o._id, "pay")}>Pay</Button>;
        if (o.status === "paid") return <Button type="primary" onClick={() => act(o._id, "complete")}>Complete</Button>;
        return null;
      },
    },
  ];

  return (
    <>
      <Table rowKey="_id" dataSource={orders} columns={columns} pagination={false} />
      <Modal
        title={reviewOrder && "Review: " + reviewOrder.title}
        open={!!reviewOrder}
        onOk={sendReview}
        onCancel={() => setReviewOrder(null)}
        okText="Send"
      >
        <Rate value={rating} onChange={setRating} />
        <Input.TextArea
          rows={3}
          placeholder="Comment (optional)"
          value={comment}
          onChange={(e) => setComment(e.target.value)}
          style={{ marginTop: 12 }}
        />
      </Modal>
    </>
  );
}
