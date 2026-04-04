variable "product_id" { type = string }
variable "domain" { type = string }
variable "owner" { type = string }
variable "description" { type = string }
variable "output_ports" {
  type    = list(string)
  default = []
}
variable "tags" {
  type    = list(string)
  default = []
}
