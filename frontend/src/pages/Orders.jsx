import { useEffect, useState } from "react";
import { Button, Input, Modal, Rate, Table, Tag, message } from "antd";
import { Link } from "react-router-dom";
import { api, currentUser } from "../api";
import { StatusTag } from "../common";

// Orders where I am the buyer or the seller.
// Buyer: Pay (pending) -> Complete (paid). After completed, both sides can leave a review.
export default function Orders() {
  const [orders, setOrders] = useState([]);
  const [reviewOrder, setReviewOrder] = useState(null); // the order being reviewed (opens the modal)
  const [rating, setRating] = useState(5);
  const [comment, setComment] = useState("");
  const user = currentUser();
  const myId = user._id;

  async function load() {
    setOrders(await api("/orders"));
  }

  useEffect(() => {
    load();
  }, []);

  // Errors from the backend are shown as a popup by api()
  async function act(orderId, action) {
    await api(`/orders/${orderId}/${action}`, "POST");
    load();
  }

  async function sendReview() {
    await api(`/orders/${reviewOrder._id}/review`, "POST", { rating, comment }); // e.g. "You already reviewed this order"
    message.success("Review saved");
    load(); // the order now has reviewed: true
    setReviewOrder(null);
    setComment("");
    setRating(5);
  }

  const columns = [
    { title: "Item", dataIndex: "title" },
    { title: "Price", dataIndex: "price" },
    {
      title: "My role",
      render: (_, o) => (o.buyerId === myId ? <Tag color="purple">Buyer</Tag> : <Tag color="cyan">Seller</Tag>),
    },
    {
      title: "Other side",
      render: (_, o) => {
        const otherId = o.buyerId === myId ? o.sellerId : o.buyerId;
        return <Link to={"/users/" + otherId}>Profile</Link>;
      },
    },
    { title: "Status", dataIndex: "status", render: (s) => <StatusTag status={s} /> },
    {
      title: "Action",
      render: (_, o) => {
        if (o.status === "completed" && o.reviewed) return <Tag color="green">Reviewed</Tag>;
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
      <h2>My orders</h2>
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
