import { useEffect, useState } from "react";
import { Button, Form, Input, InputNumber, Select, Space, Upload } from "antd";
import { useNavigate } from "react-router-dom";
import { api, upload } from "../api";

// Prefilled so a demo auction can be created with a few clicks (it ends in 5 minutes)
const DEFAULTS = { startPrice: 10, bidIncrement: 1, days: 0, hours: 0, minutes: 5 };

export default function CreateAuction() {
  const [categories, setCategories] = useState([]);
  const [category, setCategory] = useState(null);
  const navigate = useNavigate();

  useEffect(() => {
    api("/categories").then(setCategories);
  }, []);

  async function submit(values) {
    const { days, hours, minutes, image, ...rest } = values;
    // The backend wants an end time, so turn "ends in" into a date: now + duration
    const durationMs = (((days || 0) * 24 + (hours || 0)) * 60 + (minutes || 0)) * 60 * 1000;
    // The backend generates a picture for every auction; an uploaded photo is added after the auction exists
    const auction = await api("/auctions", "POST", {
      ...rest,
      endAt: new Date(Date.now() + durationMs).toISOString(),
    });
    if (image?.length) {
      // The auction exists already. If the photo is rejected, upload() shows why, and we still open the auction.
      await upload("/auctions/" + auction._id + "/images", image[0].originFileObj).catch(() => {});
    }
    navigate("/auctions/" + auction._id);
  }

  return (
    <>
      <h2>Create auction</h2>
      <Form onFinish={submit} initialValues={DEFAULTS} layout="vertical" style={{ maxWidth: 500 }}>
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

        {/* Attribute fields come from the selected category */}
        {category?.attributes.map((name) => (
          <Form.Item key={name} name={["attributes", name]} label={name}>
            <Input />
          </Form.Item>
        ))}

        {/* beforeUpload returning false: keep the file in the form, it is sent after the auction is created */}
        <Form.Item name="image" label="Photo (optional, a picture is generated anyway)"
                   valuePropName="fileList" getValueFromEvent={(e) => e.fileList}>
          <Upload beforeUpload={() => false} maxCount={1} accept="image/png,image/jpeg,image/webp,image/gif"
                  listType="picture">
            <Button>Choose image</Button>
          </Upload>
        </Form.Item>
        <Space>
          <Form.Item name="startPrice" label="Start price">
            <InputNumber min={0} />
          </Form.Item>
          <Form.Item name="bidIncrement" label="Bid increment">
            <InputNumber min={0} />
          </Form.Item>
        </Space>
        <Form.Item label="Ends in">
          <Space>
            <Form.Item name="days" noStyle>
              <InputNumber min={0} suffix="days" style={{ width: 110 }} />
            </Form.Item>
            <Form.Item name="hours" noStyle>
              <InputNumber min={0} suffix="hours" style={{ width: 110 }} />
            </Form.Item>
            <Form.Item name="minutes" noStyle>
              <InputNumber min={0} suffix="min" style={{ width: 110 }} />
            </Form.Item>
          </Space>
        </Form.Item>
        <Button type="primary" htmlType="submit">Create</Button>
      </Form>
    </>
  );
}
