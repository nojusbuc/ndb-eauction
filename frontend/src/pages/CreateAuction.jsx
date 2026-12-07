import { useEffect, useState } from "react";
import { Button, DatePicker, Form, Input, InputNumber, Select } from "antd";
import { useNavigate } from "react-router-dom";
import { api } from "../api";

export default function CreateAuction() {
  const [categories, setCategories] = useState([]);
  const [category, setCategory] = useState(null);
  const navigate = useNavigate();

  useEffect(() => {
    api("/categories").then(setCategories);
  }, []);

  async function submit(values) {
    const auction = await api("/auctions", "POST", {
      ...values,
      images: values.image ? [values.image] : [],
      endAt: values.endAt.toISOString(),
    });
    navigate("/auctions/" + auction._id);
  }

  return (
    <>
      <h2>Create auction</h2>
      <Form onFinish={submit}>
        <Form.Item name="title" label="Title">
          <Input />
        </Form.Item>
        <Form.Item name="description" label="Description">
          <Input.TextArea />
        </Form.Item>
        <Form.Item name="categoryId" label="Category">
          <Select
            options={categories.map((c) => ({ value: c._id, label: c.name }))}
            onChange={(id) => setCategory(categories.find((c) => c._id === id))}
          />
        </Form.Item>

        {/* Attr fields come from the selected category */}
        {category?.attributes.map((name) => (
          <Form.Item key={name} name={["attributes", name]} label={name}>
            <Input />
          </Form.Item>
        ))}

        <Form.Item name="image" label="Image URL">
          <Input />
        </Form.Item>
        <Form.Item name="startPrice" label="Start price">
          <InputNumber />
        </Form.Item>
        <Form.Item name="bidIncrement" label="Bid increment">
          <InputNumber />
        </Form.Item>
        <Form.Item name="endAt" label="Ends at">
          <DatePicker showTime />
        </Form.Item>
        <Button htmlType="submit">Create</Button>
      </Form>
    </>
  );
}
