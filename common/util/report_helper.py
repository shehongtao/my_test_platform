import os
from jinja2 import Environment, FileSystemLoader


def generate_summary_html(body, report_path, root_path):
    template_path = os.path.join(root_path, "template")
    report_name = os.path.join(report_path, "summary.html")
    env = Environment(loader=FileSystemLoader(template_path))
    template = env.get_template("template_summary.html")
    with open(report_name, 'w+') as fout:
        html_content = template.render(body=body)
        fout.write(html_content)

def generate_case_html(body, report_path, root_path):
    template_path = os.path.join(root_path, "template")
    report_name = os.path.join(report_path, "case_result.html")
    env = Environment(loader=FileSystemLoader(template_path))
    template = env.get_template("template_case.html")
    with open(report_name, 'w+') as fout:
        html_content = template.render(body=body)
        fout.write(html_content)
    pass


def generate_dataset_html(body, report_path, root_path):
    template_path = os.path.join(root_path, "template")
    report_name = os.path.join(report_path, "dataset_result.html")
    env = Environment(loader=FileSystemLoader(template_path))
    template = env.get_template("template_dataset.html")
    with open(report_name, 'w+') as fout:
        html_content = template.render(body=body)
        fout.write(html_content)


def generate_pic_html(body, report_path, root_path):
    template_path = os.path.join(root_path, "template")
    report_name = report_path + ".html"
    env = Environment(loader=FileSystemLoader(template_path))
    template = env.get_template("template_pic.html")
    with open(report_name, 'w+') as fout:
        html_content = template.render(body=body)
        fout.write(html_content)

