import { Alert, Button, Form, Input, InputNumber } from "antd";
import { useNavigate, useSearchParams } from "react-router-dom";
import { api } from "../api";

export default function Login() {
  const navigate = useNavigate();
  const [params] = useSearchParams();

  // returns {token, user}
  async function submit(path, values) {
    const data = await api(path, "POST", values);
    localStorage.setItem("token", data.token);
    localStorage.setItem("user", JSON.stringify(data.user));
    navigate("/");
  }

  return (
    <>
      {params.has("expired") && (
        <Alert type="warning" showIcon title="Your session has expired, please log in again" style={{ marginBottom: 16 }} />
      )}
      <h2>Login</h2>
      <Form onFinish={(values) => submit("/login", values)}>
        <Form.Item name="email" label="Email">
          <Input />
        </Form.Item>
        <Form.Item name="password" label="Password">
          <Input.Password />
        </Form.Item>
        <Button htmlType="submit">Login</Button>
      </Form>

      <h2>Register</h2>
      <Form onFinish={(values) => submit("/register", values)}>
        <Form.Item name="name" label="Name">
          <Input />
        </Form.Item>
        <Form.Item name="surname" label="Surname">
          <Input />
        </Form.Item>
        <Form.Item name="email" label="Email">
          <Input />
        </Form.Item>
        <Form.Item name="password" label="Password">
          <Input.Password />
        </Form.Item>
        <Form.Item name="birthYear" label="Birth year">
          <InputNumber />
        </Form.Item>
        <Form.Item name="address" label="Address">
          <Input />
        </Form.Item>
        <Button htmlType="submit">Register</Button>
      </Form>
    </>
  );
}
